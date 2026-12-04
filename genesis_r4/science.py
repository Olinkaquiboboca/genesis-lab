"""Regras qualitativas: não há escores de gravidade nem simulação terapêutica."""
from itertools import product
from collections import Counter
from fractions import Fraction
from genesis.engine import canonical, digest
from genesis_r3.science import CYP_MAP, g6pd

SOURCES = {
 'HBB': 'https://www.ncbi.nlm.nih.gov/books/NBK1377/',
 'HBB_variant': 'https://www.ncbi.nlm.nih.gov/clinvar/variation/15333/',
 'SUS': 'https://www.gov.br/saude/pt-br/assuntos/pcdt/d/doenca-falciforme/view',
 'ABO': 'https://www.ncbi.nlm.nih.gov/books/NBK2267/',
 'FUT1': 'https://www.ncbi.nlm.nih.gov/books/NBK2268/',
 'OCA': 'https://www.ncbi.nlm.nih.gov/books/NBK590568/',
 'OCA2_variant': 'https://www.ncbi.nlm.nih.gov/clinvar/variation/2677399/',
 'CYP': 'https://pmc.ncbi.nlm.nih.gov/articles/PMC9287492/',
 'G6PD': 'https://pmc.ncbi.nlm.nih.gov/articles/PMC10281211/',
 'G6PD_variant': 'https://www.ncbi.nlm.nih.gov/clinvar/variation/100057/',
 'COEXIST': 'https://pubmed.ncbi.nlm.nih.gov/30239377/',
 'PEN': 'https://medlineplus.gov/genetics/understanding/inheritance/penetranceexpressivity/'
}
GENES=('HBB','ABO','OCA2','CYP2C19','G6PD')
# Classificação epistemológica, não intensidade clínica.
def claim(id,kind,text,refs):
    if kind not in ('determinado_no_painel','previsao_qualitativa','mecanismo','indeterminado','contexto_hipotetico','evidencia_necessaria'):
        raise ValueError('Categoria inválida')
    return {'id':id,'kind':kind,'text':text,'refs':list(refs)}

def scene(id,scale,title,plain,technical,refs):
    return {'id':id,'scale':scale,'title':title,'plain':plain,'technical':technical,'refs':list(refs),'asset_key':id,'asset_status':'nao_produzido'}

def route(g,title,claims,scenes,clinical):
    return {'id':g,'title':title,'claims':claims,'scenes':scenes,'clinical_summary':clinical,
            'entry_scene':scenes[0]['id'],'navigation':'livre_na_rota','scope':'Caso virtual; informação educativa, não diagnóstico ou prescrição.'}

def expression(genotypes,karyotype,x):
    if set(genotypes)!=set(GENES[:-1]): raise ValueError('Painel incompatível')
    h=canonical('HBB',genotypes['HBB']); a=canonical('ABO',genotypes['ABO']); o=canonical('OCA2',genotypes['OCA2'])
    c=tuple(sorted(genotypes['CYP2C19'])); metabolizer=CYP_MAP[c]
    gx=g6pd(karyotype,x)['technical']['phenotype']; xx=tuple(sorted(x))
    ss=h==('S','S'); has_s='S' in h; alb=o==('R136Ter','R136Ter')
    group=''.join(sorted(set(a)-{'O'})) or 'O'
    hlabel='Anemia falciforme (HbSS)' if ss else 'Traço falciforme' if has_s else 'Sem HbS estudada'
    olabel='Albinismo oculocutâneo tipo 2 (modelo)' if alb else 'Portador da variante OCA2' if 'R136Ter' in o else 'Sem a variante OCA2 estudada'
    hpattern='HbS presente; HbA ausente' if ss else 'HbA e HbS presentes' if has_s else 'HbA presente; HbS ausente'
    routes=[route('HBB',hlabel,[
      claim('hbb.genotype','determinado_no_painel','Genótipo '+ '/'.join(h)+': '+hlabel,['HBB']),
      claim('hbb.hemoglobin','previsao_qualitativa',hpattern+'; padrão esperado após a primeira infância, sem transfusão recente e dentro dos alelos estudados.',['HBB']),
      claim('hbb.severity','indeterminado','Frequência de crises, sintomas, HbF individual e gravidade não deduzidos.',['HBB']),
      claim('hbb.exam','evidencia_necessaria','Estudo das hemoglobinas e, quando indicado, análise molecular.',['HBB','SUS'])], [
      scene('hbb-body','organismo','Circulação',hlabel+'; a aparência não confirma o genótipo.','HbSS não exige sintomas presentes em todo momento.',['HBB']),
      scene('hbb-cell','celular','Hemácias','A HbS pode favorecer alterações de forma das hemácias quando desoxigenada.' if has_s else 'Neste painel não há HbS herdada.','A falcização não é uma previsão da forma de todas as hemácias.',['HBB']),
      scene('hbb-protein','molecular','Hemoglobina',hpattern+'.','A polimerização da HbS desoxigenada contribui para hemólise e vaso-oclusão; a HbF pode modular o processo.',['HBB']),
      scene('hbb-gene','genetica','Gene HBB','Compare os alelos A e S.','NM_000518.5:c.20A>T; GAG → GTG, Glu → Val.',['HBB_variant']),
      scene('hbb-test','evidencia','Investigação','Exames de hemoglobinas ajudam a distinguir os padrões.','Não simulamos resultado medido; idade, transfusões e outros alelos mudam a interpretação.',['HBB','SUS'])],
      ('A hidroxiureia pode aumentar a HbF e integra o cuidado de pessoas elegíveis com doença falciforme; acompanhamento e prevenção de complicações dependem de avaliação clínica.' if ss else 'Traço falciforme não equivale a HbSS; orientação genética e avaliação quando indicada.' if has_s else 'A ausência de HbS estudada não exclui outras condições; cuidados preventivos continuam relevantes.')),
    route('ABO','Grupo '+group,[
      claim('abo.group','determinado_no_painel','Grupo '+group+' sob a hipótese de antígeno H disponível.',['ABO','FUT1']),
      claim('abo.compat','indeterminado','Compatibilidade transfusional não inferida; Rh e outros sistemas não estudados.',['ABO']),
      claim('abo.test','evidencia_necessaria','Tipagem e testes pré-transfusionais.',['ABO'])],[
      scene('abo-blood','celular','Hemácias','Grupo '+group+' no modelo.','Grupo depende da expressão de antígenos, não da cor do sangue.',['ABO']),
      scene('abo-membrane','subcelular','Membrana','Antígenos A/B previstos: '+(group if group!='O' else 'nenhum dos dois')+'.','As transferases A/B modificam um precursor H.',['ABO','FUT1']),
      scene('abo-gene','genetica','Gene ABO','A e B podem se expressar juntos.','Genótipo '+ '/'.join(a)+'; classes funcionais simplificadas.',['ABO']),
      scene('abo-test','evidencia','Tipagem','O grupo não basta para autorizar transfusão.','Laboratório investiga antígenos, anticorpos e compatibilidade.',['ABO'])],
      'A tipagem sanguínea é um exemplo de informação biológica relevante ao cuidado; o painel não autoriza transfusões.'),
    route('OCA2',olabel,[
      claim('oca.genotype','determinado_no_painel',olabel+'.',['OCA','OCA2_variant']),
      claim('oca.pigment','previsao_qualitativa' if alb else 'indeterminado','Redução variável de pigmentação esperada.' if alb else 'Pigmentação individual não deduzida.',['OCA']),
      claim('oca.vision','indeterminado','Acuidade visual, tonalidade exata e sintomas individuais desconhecidos.',['OCA']),
      claim('oca.test','evidencia_necessaria','Avaliação oftalmológica e análise genética conforme contexto.',['OCA'])],[
      scene('oca-skin','organismo','Pele, cabelo e olhos','Pigmentação variável.' if alb else 'A cor não pode ser deduzida deste painel.','O albinismo oculocutâneo também envolve o sistema visual.',['OCA']),
      scene('oca-cell','celular','Melanócito','Células produzem melanina em melanossomos.','A melanogênese depende de várias proteínas.',['OCA']),
      scene('oca-organelle','subcelular','Melanossomo','A proteína OCA2 participa da pigmentação.','Perda de função bialélica pode comprometer a melanogênese.',['OCA','OCA2_variant']),
      scene('oca-gene','genetica','Gene OCA2','Compare as duas cópias herdadas.','NM_000275.3:c.406C>T (p.Arg136Ter); genótipo '+ '/'.join(o)+'.',['OCA2_variant']),
      scene('oca-test','evidencia','Investigação visual','A aparência não determina a acuidade visual.','Exames oftalmológicos avaliam manifestações individuais.',['OCA'])],
      ('No albinismo, avaliação individual pode orientar cuidado oftalmológico e proteção solar; não há previsão de sintomas.' if alb else 'A orientação genética pode esclarecer a transmissão; uma variante não basta para prever a pigmentação.' if 'R136Ter' in o else 'Ausência da variante estudada não exclui outras causas de albinismo.')),
    route('CYP2C19','Metabolizador '+metabolizer+' previsto',[
      claim('cyp.diplotype','determinado_no_painel','Diplótipo '+ '/'.join(c)+'.',['CYP']),
      claim('cyp.activity','previsao_qualitativa','Fenótipo metabolizador '+metabolizer+' previsto por tabela CPIC.',['CYP']),
      claim('cyp.outcome','indeterminado','Atividade medida, eficácia, eventos clínicos e indicação de medicamento desconhecidos.',['CYP']),
      claim('cyp.context','evidencia_necessaria','Indicação clínica, outros medicamentos e contexto assistencial.',['CYP'])],[
      scene('cyp-liver','organismo','Fígado','Enzimas participam do processamento de medicamentos.','CYP2C19 contribui para a bioativação do clopidogrel.',['CYP']),
      scene('cyp-cell','celular','Hepatócito','O metabolismo pode variar entre pessoas.','Outras enzimas e fatores também participam.',['CYP']),
      scene('cyp-enzyme','molecular','Enzima CYP2C19','Metabolizador '+metabolizer+' previsto.','Categoria farmacogenética não equivale à atividade enzimática medida.',['CYP']),
      scene('cyp-gene','genetica','Haplótipos CYP2C19','Compare os alelos estrela.','Diplótipo '+ '/'.join(c)+'; tabela CPIC, não soma de pontuações.',['CYP']),
      scene('cyp-clinical','evidencia','Contexto clínico','O mesmo resultado pode ter relevância diferente conforme a indicação.','A diretriz trata contextos cardiovasculares e neurovasculares específicos.',['CYP'])],
      'A farmacogenômica pode orientar decisões quando há indicação clínica; não prevê sucesso individual nem escolhe medicamentos neste simulador.'),
    route('G6PD','G6PD: '+gx,[
      claim('g6.genotype','determinado_no_painel',karyotype+'; '+ '/'.join(xx)+'.',['G6PD_variant','G6PD']),
      claim('g6.activity','indeterminado' if gx=='variável' else 'previsao_qualitativa','Atividade variável; genótipo não basta.' if gx=='variável' else gx+'; sem valor medido.',['G6PD']),
      claim('g6.hemolysis','indeterminado','Hemólise atual, intensidade e atividade enzimática numérica não deduzidas.',['G6PD']),
      claim('g6.test','evidencia_necessaria','Avaliação enzimática e contexto de coleta; transfusão ou hemólise recente podem mascarar deficiência.',['G6PD'])],[
      scene('g6-cell','celular','Hemácia','A hemácia precisa de defesa contra estresse oxidativo.','A deficiência pode aumentar vulnerabilidade à hemólise.',['G6PD']),
      scene('g6-pathway','molecular','Defesa oxidativa','G6PD contribui para produção de NADPH.','Exposições oxidantes podem precipitar hemólise em pessoas deficientes.',['G6PD']),
      scene('g6-gene','genetica','Gene G6PD','A transmissão depende do cromossomo X.','Heterozigotos XX podem ter atividade variável pela inativação do X.',['G6PD','G6PD_variant']),
      scene('g6-test','evidencia','Atividade enzimática','Um exame deve ser interpretado no seu contexto.','Hemólise e transfusão recentes podem elevar a atividade medida.',['G6PD'])],
      'A avaliação genética e enzimática pode contribuir para decisões clínicas. Não simulamos exposição a medicamentos nem resposta individual.')]
    coexist=[]
    if ss and 'D' in xx:
        coexist.append(claim('coexist.hbb.g6pd','indeterminado','HbSS e variante G6PD coexistem; não somamos gravidade nem atribuímos hemólise atual a uma causa sem evidências.',['HBB','G6PD','COEXIST']))
    visual={'pigmentacao':'reducao_variavel' if alb else 'nao_determinada','cor_pele':None,'cor_olhos':None,'cor_cabelo':None,'altura':None,'fisionomia':None,'sintomas_visiveis':None,'politica':'Representação artística separada do genótipo; não inferir etnia, identidade de gênero ou gravidade.'}
    return {'routes':routes,'coexistence':coexist,'visual_constraints':visual,'clinical_summary':'Genes ajudam a compreender diferenças biológicas. Exames, histórico e ambiente complementam a investigação e orientam o cuidado individualizado.'}

# Contextos comparativos não são eventos sorteados nem exames deste indivíduo.
def comparisons(routes):
    ids={r['id']:r for r in routes}; out=[]
    def add(id,g,title,contexts,lesson,refs):
        out.append({'id':id,'route':g,'title':title,'kind':'contexto_hipotetico','contexts':contexts,'lesson':lesson,'refs':refs,'applied_to_individual':False,'probability':None})
    if ids['HBB']['title'].startswith('Anemia'):
        add('hbf','HBB','Mesmo HbSS, diferentes níveis de HbF',['Caso hipotético com HbF relativamente elevada','Caso hipotético com HbF relativamente baixa'],'HbF pode limitar polimerização; não permite calcular gravidade individual.',['HBB'])
    add('g6-collection','G6PD','O momento da coleta importa',['Amostra sem hemólise ou transfusão recente conhecidas','Amostra após hemólise ou transfusão recente'],'O segundo contexto pode mascarar deficiência; não inventamos resultado de laboratório.',['G6PD'])
    if ids['OCA2']['title'].startswith('Albinismo'):
        add('oca-environment','OCA2','Pigmentação e ambiente',['Exposição solar com proteção','Exposição solar sem proteção'],'O ambiente pode influenciar o risco de dano solar; não modifica o genótipo herdado nem prevê dano individual.',['OCA'])
    add('cyp-indication','CYP2C19','Mesmo diplótipo, diferentes situações clínicas',['Sem indicação clínica conhecida de clopidogrel','Contexto de intervenção coronária percutânea em que o tratamento é avaliado'],'Uma categoria genética não cria indicação de medicamento. A relevância depende do contexto.',['CYP'])
    return out

def epistasis(abo,fut1):
    a=canonical('ABO',abo)
    if not isinstance(fut1,(tuple,list)) or len(fut1)!=2 or any(x not in ('H','h') for x in fut1): raise ValueError('FUT1 abstrato inválido')
    h='H' in fut1; group=''.join(sorted(set(a)-{'O'})) or 'O'
    return {'ABO':list(a),'FUT1':sorted(fut1),'H_precursor_simplified':h,'AB_antigens':list(group) if h and group!='O' else [],'interpretation':'expressão ABO usual no modelo' if h else 'deficiência de H; expressão A/B mascarada neste modelo','scope':'Experimento separado; não atribuído ao indivíduo. FUT2, para-Bombay, variantes reais e tipagem não modelados; não diagnostica Bombay.','refs':['ABO','FUT1']}

def epistasis_demo():
    counts=Counter()
    for a,b,c,d in product(('A','O'),('B','O'),('H','h'),('H','h')):
        r=epistasis((a,b),(c,d)); counts['H_ausente' if not r['H_precursor_simplified'] else ''.join(r['AB_antigens']) or 'O_usual']+=1
    return {'cross':'AO Hh × BO Hh','assumption':'Loci independentes, classes funcionais idealizadas, sem FUT2.','probabilities':{k:str(Fraction(v,16)) for k,v in sorted(counts.items())},'contrast':[epistasis(('A','B'),('H','h')),epistasis(('A','B'),('h','h'))],'scope':'Laboratório separado, não expande o catálogo humano.'}

def penetrance_demo(q='1/2'):
    p=Fraction(q)
    if not 0<=p<=1: raise ValueError('Penetrância hipotética fora do intervalo')
    return {'kind':'experimento_abstrato','variant_probability':'1/2','conditional_penetrance':str(p),'joint_variant_and_manifestation':str(p/2),'scope':'P(variante e manifestação)=P(variante)×P(manifestação|variante). Não é taxa humana real nem estima risco total; sem modelo dos não portadores.','refs':['PEN']}
