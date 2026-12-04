"""Interpretações delimitadas, sem prescrição. Referências consultadas na R3."""
CPIC='https://pmc.ncbi.nlm.nih.gov/articles/PMC9287492/'
PHARMVAR='https://www.pharmvar.org/gene/CYP2C19'
GCPIC='https://pmc.ncbi.nlm.nih.gov/articles/PMC10281211/'
GVAR='https://www.ncbi.nlm.nih.gov/clinvar/variation/100057/'
GML='https://medlineplus.gov/genetics/condition/glucose-6-phosphate-dehydrogenase-deficiency/'
CYP_MAP={('*1','*1'):'normal',('*1','*2'):'intermediário',('*1','*17'):'rápido',('*2','*2'):'lento',('*17','*2'):'intermediário',('*17','*17'):'ultrarrápido'}
SCIENCE={'cyp_table':{'/'.join(k):v for k,v in CYP_MAP.items()},'cyp_refs':[CPIC,PHARMVAR],'g6pd_refs':[GCPIC,GVAR,GML], 'g6pd_variant':'NM_001042351.3:c.563C>T (p.Ser188Phe)', 'g6pd_rule':'N/D XX: variável; D em XY ou D/D XX: deficiência prevista; N somente: função normal assumida no painel', 'version':'r3.0'}

def cyp(pair):
    pair=tuple(sorted(pair)); status=CYP_MAP[pair]
    return {'locus':'CYP2C19','id':'cyp2c19-'+status,'label':'Metabolizador '+status+' previsto','accessible':{'label':'Metabolizador '+status+' previsto','explanation':'Variantes podem alterar o funcionamento de uma enzima que processa medicamentos.'},'technical':{'chromosome':10,'diplotype':list(pair),'phenotype':status,'alleles':{'*1':'função normal assumida; haplótipo cadastrado','*2':'sem função; haplótipo associado a splicing aberrante','*17':'função aumentada; haplótipo cadastrado'},'refs':[CPIC,PHARMVAR]},'route':'cyp2c19-clopidogrel','clinical':'O clopidogrel precisa de bioativação. A função reduzida de CYP2C19 pode reduzir sua ativação; a indicação clínica e outros fatores importam. Não se prevê resposta, dose nem escolha individual.','scope':'Três classes de haplótipos previamente definidos. Não se infere alelo estrela por um SNP isolado nem se prevê atividade medida.'}

def g6pd(sex,pair):
    pair=tuple(sorted(pair))
    if sex not in ('XX','XY') or len(pair)!=(2 if sex=='XX' else 1) or any(a not in ('N','D') for a in pair): raise ValueError('G6PD incompatível com modelo cromossômico')
    status='variável' if pair==('D','N') else 'deficiência prevista' if 'D' in pair else 'função normal assumida no painel'
    return {'locus':'G6PD','id':'g6pd-'+status,'label':'G6PD: '+status,'accessible':{'label':'G6PD: '+status,'explanation':'Esta enzima ajuda as hemácias a se protegerem do estresse oxidativo.'},'technical':{'chromosome':'X','karyotype':sex,'genotype':list(pair),'variant':SCIENCE['g6pd_variant'],'phenotype':status,'refs':[GCPIC,GVAR,GML]},'route':'g6pd-oxidative-stress','clinical':'A atividade enzimática pode ser investigada por exame. Em heterozigotos XX a inativação do X torna a atividade variável; não é possível deduzi-la do genótipo sozinho. Exposições oxidantes podem precipitar hemólise em pessoas deficientes.','scope':'N é cópia funcional assumida, D representa a variante Mediterranean cadastrada. Sem previsão de sintomas, atividade percentual ou resposta medicamentosa; somente XX/XY.'}
