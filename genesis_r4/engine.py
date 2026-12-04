"""R4: interpreta registros R3 verificados; nenhuma alteração na transmissão."""
from genesis.engine import canonical_json, digest
from genesis_r3.engine import Engine as R3
from .science import expression, comparisons, SOURCES
from pathlib import Path
import hashlib, json

VERSION='genesis-r4.0'
# A impressão inclui o próprio módulo científico e a implementação do contrato.
# Alterações na ciência geram uma nova identidade e não passam silenciosamente por replay.
def module_hash():
    return digest({name:hashlib.sha256((Path(__file__).parent/name).read_bytes()).hexdigest() for name in ('science.py','engine.py')})

class Engine:
    def __init__(self):
        self.heredity=R3()
        self.rules_hash=module_hash()
    def from_r3(self,record):
        verified=self.heredity.replay(record)
        result=expression(verified['genotypes'],verified['karyotype'],verified['G6PD'])
        report={'engine_version':VERSION,'rules_sha256':self.rules_hash,'inheritance':verified,
                'individual_id':verified['result_sha256'],'interpretation':result,'comparisons':comparisons(result['routes']),
                'sources':SOURCES,'scope':'Simulação educativa; contextos comparativos não são fatos observados no indivíduo, nem previsões clínicas.'}
        report=json.loads(canonical_json(report)); report['result_sha256']=digest(report)
        return report
    def conceive(self,a,b,seed=None): return self.from_r3(self.heredity.conceive(a,b,seed))
    def replay(self,report):
        if not isinstance(report,dict) or report.get('engine_version')!=VERSION or report.get('rules_sha256')!=self.rules_hash: raise ValueError('Versão/regras incompatíveis')
        try: new=self.from_r3(report['inheritance'])
        except (KeyError,IndexError,TypeError) as e: raise ValueError('Registro inválido') from e
        if canonical_json(new)!=canonical_json(report): raise ValueError('Registro divergente')
        return new
    def overview(self,report):
        r=self.replay(report)
        return {'individual_id':r['individual_id'],'routes':[{'id':x['id'],'title':x['title'],'intro':x['claims'][0],'entry_scene':x['entry_scene'],'steps':len(x['scenes'])} for x in r['interpretation']['routes']], 'clinical_summary':r['interpretation']['clinical_summary']}
    def scene(self,report,route_id,scene_id=None):
        r=self.replay(report)
        routes={x['id']:x for x in r['interpretation']['routes']}
        if route_id not in routes: raise ValueError('Rota desconhecida')
        route=routes[route_id]; ids=[x['id'] for x in route['scenes']]; scene_id=scene_id or route['entry_scene']
        if scene_id not in ids: raise ValueError('Cena não pertence à rota')
        i=ids.index(scene_id)
        return {'individual_id':r['individual_id'],'route_id':route_id,'scene':route['scenes'][i], 'position':i+1,'total':len(ids),'previous':ids[i-1] if i else None,'next':ids[i+1] if i+1<len(ids) else None,'available_scenes':ids,'back':'overview','clinical_summary':route['clinical_summary'] if i+1==len(ids) else None}
