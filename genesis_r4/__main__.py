import argparse, json
from pathlib import Path
from genesis.engine import read_json
from .engine import Engine
from .science import epistasis_demo, penetrance_demo

def main():
    p=argparse.ArgumentParser(description='Genesis R4 — motor educativo de expressão e investigação')
    subs=p.add_subparsers(dest='cmd',required=True)
    for name in ('conceive','odds'):
        s=subs.add_parser(name); s.add_argument('a'); s.add_argument('b')
        if name=='conceive': s.add_argument('--seed'); s.add_argument('--out')
    subs.add_parser('list'); c=subs.add_parser('card'); c.add_argument('code')
    for name in ('import-r3','replay','overview','scene'):
        s=subs.add_parser(name); s.add_argument('file')
        if name=='import-r3': s.add_argument('--out')
        if name=='scene': s.add_argument('route'); s.add_argument('scene',nargs='?')
    subs.add_parser('epistasis'); s=subs.add_parser('penetrance'); s.add_argument('--q',default='1/2')
    a=p.parse_args()
    try:
        e=Engine()
        if a.cmd=='conceive': r=e.conceive(a.a,a.b,a.seed)
        elif a.cmd=='odds': r=e.heredity.odds(a.a,a.b)
        elif a.cmd=='list': r=e.heredity.cards()
        elif a.cmd=='card': r=e.heredity.card(a.code)
        elif a.cmd=='import-r3': r=e.from_r3(read_json(a.file))
        elif a.cmd=='replay': r=e.replay(read_json(a.file))
        elif a.cmd=='overview': r=e.overview(read_json(a.file))
        elif a.cmd=='scene': r=e.scene(read_json(a.file),a.route,a.scene)
        elif a.cmd=='epistasis': r=epistasis_demo()
        else: r=penetrance_demo(a.q)
        text=json.dumps(r,ensure_ascii=False,indent=2)+'\n'
        if getattr(a,'out',None):
            with Path(a.out).open('x',encoding='utf8') as f: f.write(text)
        else: print(text,end='')
    except (ValueError,KeyError,TypeError,OSError,IndexError,ZeroDivisionError) as exc: p.exit(2,f'Erro: {exc}\n')
if __name__=='__main__': main()
