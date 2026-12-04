#!/usr/bin/env python3
"""Check a reviewed commit and optionally push one recovery branch. Never stage or commit."""
import argparse
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
POLICY = ROOT / 'handoff/workflow/git-policy.json'

class Refused(Exception):
    pass

def git(root, *args):
    p = subprocess.run(['git', '-C', str(root), *args], capture_output=True, text=True)
    if p.returncode:
        # Do not echo raw config or URLs potentially containing credentials.
        raise Refused(f'git {args[0]} falhou (exit {p.returncode}). Confira localmente.')
    return p.stdout.strip()

def inspect(root, policy):
    if Path(git(root, 'rev-parse', '--show-toplevel')).resolve() != root.resolve():
        raise Refused('Raiz Git diferente da raiz do projeto. Não use um repositório pai.')
    branch = git(root, 'branch', '--show-current')
    if branch != policy['checkpoint_branch']:
        raise Refused('Branch de trabalho incorreta ou HEAD destacado; não enviar.')
    for opts in (('--all',), ('--push', '--all')):
        urls = git(root, 'remote', 'get-url', *opts, policy['remote']).splitlines()
        if len(urls) != 1 or urls[0] not in policy['accepted_urls']:
            raise Refused('Remote de fetch/push diferente do destino autorizado ou múltiplas URLs.')
    if git(root, 'status', '--porcelain', '--untracked-files=normal'):
        raise Refused('Há alterações não commitadas. Revise, preserve trabalho e faça checkpoint antes do push.')
    return {'repository': policy['repository'], 'branch': branch, 'commit': git(root, 'rev-parse', '--verify', 'HEAD')}

def push_command(root, policy, snapshot):
    # Explicit commit and ref, no tags, no force, no submodule publication.
    return ['git', '-C', str(root), '-c', 'remote.origin.mirror=false', '-c', 'push.followTags=false', '-c', 'push.recurseSubmodules=no', 'push', '--porcelain', policy['remote'], f"{snapshot['commit']}:refs/heads/{policy['checkpoint_branch']}"]

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--push', action='store_true', help='Push real do commit revisado; autorize rede e revise privacidade antes.')
    args = ap.parse_args()
    try:
        policy = json.loads(POLICY.read_text(encoding='utf-8'))
        snapshot = inspect(ROOT, policy)
        print(json.dumps(dict(snapshot, mode='push' if args.push else 'local-check', note='Não verifica conteúdo, licença, visibilidade, autenticação ou estado remoto.'), ensure_ascii=False, indent=2), flush=True)
        if not args.push:
            return 0
        result = subprocess.run(push_command(ROOT, policy, snapshot))
        if result.returncode:
            print('Push não confirmado. Commit local preservado; verifique rede, autenticação ou divergência. Não force.', file=sys.stderr)
        return result.returncode
    except (Refused, OSError, ValueError, KeyError) as exc:
        print(f'BLOCKED: {exc}', file=sys.stderr)
        return 2

if __name__ == '__main__':
    raise SystemExit(main())
