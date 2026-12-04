import argparse,json
from pathlib import Path
from fractions import Fraction
from genesis.engine import read_json
from .engine import Engine
from .linkage import demo

def main():
    parser=argparse.ArgumentParser(description='Genesis R3, laboratório genético educacional')
    sub=parser.add_subparsers(dest='cmd',required=True)
    sub.add_parser('list'); c=sub.add_parser('card'); c.add_argument('code')
    for name in ('odds','conceive'):
        p=sub.add_parser(name); p.add_argument('a'); p.add_argument('b')
        if name=='conceive': p.add_argument('--seed'); p.add_argument('--out')
    r=sub.add_parser('replay'); r.add_argument('file'); l=sub.add_parser('linkage'); l.add_argument('--r',default='1/10')
    a=parser.parse_args()
    try:
        e=Engine()
        if a.cmd=='list': result=e.cards()
        elif a.cmd=='card': result=e.card(a.code)
        elif a.cmd=='odds': result=e.odds(a.a,a.b)
        elif a.cmd=='conceive': result=e.conceive(a.a,a.b,a.seed)
        elif a.cmd=='replay': result=e.replay(read_json(a.file))
        else: result=demo(Fraction(a.r))
        s=json.dumps(result,ensure_ascii=False,indent=2)+'\n'
        if getattr(a,'out',None):
            with Path(a.out).open('x',encoding='utf8') as f: f.write(s)
        else: print(s,end='')
    except (ValueError,KeyError,TypeError,OSError,IndexError,ZeroDivisionError) as exc: parser.exit(2,f'Erro: {exc}\n')
if __name__=='__main__': main()
