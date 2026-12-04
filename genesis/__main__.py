import argparse,json,sys
from .engine import Engine,read_json

def main():
    parser=argparse.ArgumentParser(description='Genesis Lab R2 — núcleo genético educacional')
    sub=parser.add_subparsers(dest='cmd',required=True)
    sub.add_parser('list',help='Listar placas e genótipos')
    card=sub.add_parser('card'); card.add_argument('code')
    for name in ('odds','conceive'):
        p=sub.add_parser(name); p.add_argument('paterna'); p.add_argument('materna')
        if name=='conceive': p.add_argument('--seed'); p.add_argument('--out')
    p=sub.add_parser('replay'); p.add_argument('file')
    args=parser.parse_args()
    try:
        e=Engine()
        if args.cmd=='list': result=[p.record() for p in e.profiles()]
        elif args.cmd=='card': result=e.parent_card(args.code)
        elif args.cmd=='odds': result=e.odds(args.paterna,args.materna)
        elif args.cmd=='replay': result=e.replay(read_json(args.file))
        else: result=e.conceive(args.paterna,args.materna,args.seed)
        output=json.dumps(result,ensure_ascii=False,indent=2)+'\n'
        if getattr(args,'out',None):
            from pathlib import Path
            with Path(args.out).open('x',encoding='utf-8') as f: f.write(output)
        else: sys.stdout.write(output)
    except (ValueError,KeyError,TypeError,OSError) as exc: parser.exit(2,f'Erro: {exc}\n')
if __name__=='__main__': main()
