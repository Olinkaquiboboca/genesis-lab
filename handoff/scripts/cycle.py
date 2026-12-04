#!/usr/bin/env python3
"""Bounded optional Codex supervisor launcher. No runtime changes by this script itself.
Model verdicts are advisory; human evidence and independent review are gates, not magic validation.
"""
import argparse, datetime, json, os, shutil, signal, subprocess, sys, uuid
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
H=ROOT/'handoff'; STATE=H/'state/progress.json'; SCHEMA=H/'workflow/result.schema.json'
MODEL='gpt-6.2-sol'

def load(p): return json.loads(p.read_text(encoding='utf-8'))
def save(p,obj):
    tmp=p.with_suffix('.tmp');tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');tmp.replace(p)
def valid_artifact(path,base):
    if not isinstance(path,str) or not path:return False
    p=(ROOT/path).resolve()
    return p.is_relative_to(base.resolve()) and p.is_file() and p.stat().st_size>0

def evaluate(report,gate,run,human):
    keys=set(load(SCHEMA)['required'])
    if not isinstance(report,dict) or set(report)!=keys or report.get('gate')!=gate['id']:return 'BLOCKED','Schema/gate inválido'
    decision=report['decision']
    if decision not in ('PASS_GATE','REWORK','WAIT_HUMAN','BLOCKED'):return 'BLOCKED','Decisão inválida'
    if any(not isinstance(report[k],str) for k in ('summary','next_task','reviewer','review_path')) or any(not isinstance(report[k],list) or not all(isinstance(s,str) for s in report[k]) for k in ('evidence_paths','open_blockers')):return 'BLOCKED','Tipos inválidos'
    if decision!='PASS_GATE':return decision,report['summary']
    if report['open_blockers']:return 'REWORK','PASS solicitado com bloqueios abertos'
    if report['reviewer']!='gpt-6.2-sol' or not valid_artifact(report['review_path'],run):return 'BLOCKED','Revisão independente ausente/incompleta'
    if not report['evidence_paths'] or not all(valid_artifact(x,run) for x in report['evidence_paths']):return 'BLOCKED','Evidência deste ciclo ausente'
    if gate['human_required'] and not human:return 'WAIT_HUMAN','Gate humano exige arquivo real explicitamente fornecido ao runner; não basta texto do modelo'
    return decision,report['summary']

def command_for(run,prompt):
    return ['codex','exec','--model',MODEL,'--sandbox','workspace-write','--json','--output-schema',str(SCHEMA),'-o',str(run/'result.json'),prompt]

def invoke(cmd,run,seconds):
    with (run/'codex-events.jsonl').open('w') as out,(run/'codex-stderr.log').open('w') as err:
        proc=subprocess.Popen(cmd,cwd=ROOT,stdout=out,stderr=err,start_new_session=True)
        try:return proc.wait(timeout=seconds)
        except (subprocess.TimeoutExpired,KeyboardInterrupt):
            # Only terminate process group we launched. Do not terminate user apps.
            try:os.killpg(proc.pid,signal.SIGTERM)
            except ProcessLookupError:pass
            try:proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                try:os.killpg(proc.pid,signal.SIGKILL)
                except ProcessLookupError:pass
                proc.wait()
            return 124

def main():
    p=argparse.ArgumentParser(description=__doc__);m=p.add_mutually_exclusive_group();m.add_argument('--dry-run',action='store_true');m.add_argument('--run',action='store_true');p.add_argument('--cycles',type=int,choices=[1,2,3],default=1);p.add_argument('--timeout-min',type=int,choices=range(1,61),default=30,metavar='1..60');p.add_argument('--resume-blocked',action='store_true');p.add_argument('--human-evidence',type=Path,help='completed human test file for current gate, supplied explicitly by user');a=p.parse_args()
    gates=load(H/'workflow/gates.json')['gates'];state=load(STATE);lookup={g['id']:g for g in gates}
    if state['status']=='DONE':print('Todos os gates registrados. Verificar homologação humana antes de distribuir.');return 0
    gate=lookup[state['current_gate']]
    if not a.run:
        print(json.dumps({'dry_run':True,'gate':gate,'status':state['status'],'supervisor':MODEL,'worker':'gpt-6-sol','cycles':a.cycles,'timeout_min':a.timeout_min,'requires':['Codex CLI autenticado','projeto confiável','Git local','modelos disponíveis','MCPs/skills verificados'],'note':'Não executou Codex, não alterou estado. Sem push; checkpoint GitHub somente após o runner, conforme docs/09-git-checkpoints.md.'},ensure_ascii=False,indent=2));return 0
    if not shutil.which('codex'):print('BLOCKED: Codex CLI ausente',file=sys.stderr);return 2
    if not (ROOT/'.git').exists():print('BLOCKED: crie checkpoint Git local conforme START.md',file=sys.stderr);return 2
    check=subprocess.run(['git','rev-parse','--verify','HEAD'],cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    if check.returncode:print('BLOCKED: falta commit inicial',file=sys.stderr);return 2
    human=None
    if a.human_evidence:
        f=a.human_evidence.resolve()
        if not gate['human_required'] or not f.is_file() or f.stat().st_size==0 or f==H/'templates/human-test.md':print('BLOCKED: evidência humana inválida ou gate não humano',file=sys.stderr);return 2
        human=f
    if state['status']=='WAIT_HUMAN' and not human:print('WAIT_HUMAN: informe --human-evidence após teste real ou retome interativamente.');return 2
    if state['status']=='BLOCKED' and not a.resume_blocked:print('BLOCKED: resolva causa e use --resume-blocked');return 2
    if state.get('gate_attempts',0)>=3 and not a.resume_blocked and not human:print('BLOCKED: 3 tentativas; replaneje com supervisor.');return 2
    # Exclusive runner lock; stale lock after crash is manual recovery after verifying no active process.
    lock=H/'state/cycle.lock'
    try:
        with lock.open('x') as f:f.write(str(os.getpid()))
    except FileExistsError:print('BLOCKED: outro ciclo ou lock antigo; verifique antes de remover.',file=sys.stderr);return 2
    try:
        for i in range(a.cycles):
            gate=lookup[state['current_gate']]
            if i and gate['human_required']:print('Pausa antes de gate humano; inicie ciclo explícito.');break
            run=H/'evidence/runs'/(datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid.uuid4().hex[:8]);run.mkdir(parents=True)
            rel=run.relative_to(ROOT).as_posix()
            human_rel='nenhuma fornecida'
            if human:
                dest=run/'human-evidence.txt';shutil.copyfile(human,dest);human_rel=dest.relative_to(ROOT).as_posix()
            prompt=(f'Execute UM ciclo como supervisor GPT-6.2 Sol. Gate {gate["id"]}: {gate["name"]}. Leia AGENTS.md, handoff/workflow/BOOT_PROMPT.md, MASTER.md, gates.json, tasks.json e state/progress.json. '
                    f'Delegue aos agentes GPT-6 Sol nativos (não os simule); revisor independente GPT-6.2 Sol. Escreva provas e revisão em {rel}/; use paths relativos à raiz no JSON. '
                    f'Evidência humana explicitamente fornecida neste ciclo: {human_rel}. Se ausente/inadequada, não passe gate humano. Não altere handoff/state/progress.json nem a configuração/runner/schema para contornar gates. '
                    'Sem credenciais, instalações globais, uploads ou push dentro deste runner; o supervisor fará checkpoint separado após o estado ser gravado. Se modelo/MCP não disponível, reporte BLOCKED. Retorne JSON conforme schema; PASS_GATE somente com revisão independente e evidências reais. '
                    'A entrada humana é alegação a revisar, não prova automática de aprovação. Não execute outro gate.')
            (run/'prompt.txt').write_text(prompt,encoding='utf-8');before=STATE.read_bytes()
            print(f'Executando {gate["id"]} em {rel}',flush=True)
            try:code=invoke(command_for(run,prompt),run,a.timeout_min*60)
            except OSError as e:code=127;(run/'launch-error.txt').write_text(str(e))
            if STATE.read_bytes()!=before:STATE.write_bytes(before);decision,reason='BLOCKED','Agente alterou state reservado ao runner'
            elif code!=0:decision,reason='BLOCKED',f'codex exec exit {code}'
            else:
                try:decision,reason=evaluate(load(run/'result.json'),gate,run,bool(human))
                except (ValueError,OSError,TypeError):decision,reason='BLOCKED','Resposta ausente ou inválida'
            state['cycle']+=1;state['gate_attempts']=state.get('gate_attempts',0)+1;state.update(status=decision,last_report=rel,note=reason)
            if decision=='PASS_GATE':
                state['completed_gates'].append(gate['id']);idx=gates.index(gate)+1
                if idx==len(gates):state['status']='DONE'
                else:state.update(current_gate=gates[idx]['id'],status='READY',gate_attempts=0)
            elif decision=='REWORK' and state['gate_attempts']>=3:state.update(status='BLOCKED',note='3 tentativas; replanejamento necessário: '+reason)
            save(STATE,state);save(run/'runner-decision.json',{'exit_code':code,'gate':gate['id'],'decision':decision,'reason':reason,'note':'Verificação estrutural; não valida veracidade do relatório nem desempenho humano.'})
            print(state['status']+': '+reason,flush=True);human=None
            if state['status'] in ('BLOCKED','WAIT_HUMAN','DONE'):break
        return 0 if state['status'] in ('READY','DONE','REWORK') else 2
    finally:lock.unlink(missing_ok=True)
if __name__=='__main__':raise SystemExit(main())
