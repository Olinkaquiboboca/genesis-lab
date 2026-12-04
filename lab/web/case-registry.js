'use strict';
const CaseRegistry=(()=>{
 const RULE='r4+clinical-v1',CASE='hbb.investigate',REF='ref:hbb:ss:v1',METHODS=['hemoglobin.pattern','dna.HBB'];
 const choices={aa:'Sem HbS estudada; investigar outras causas se houver queixa.',as:'Traço falciforme; discutir orientação genética quando pertinente.',ss:'HbSS: anemia falciforme no modelo A/S; avaliação especializada.'};
 const hypotheses=['As hemoglobinas podem ser diferentes.','Todos os irmãos necessariamente têm o mesmo padrão.','Ainda não sei; quero investigar.'];
 function available(manifests){return manifests.filter(x=>x.id===CASE&&x.status==='preview'&&x.ruleVersion===RULE&&x.completionPolicy==='hbb_evidence_linked_care_v1'&&JSON.stringify(x.methods)===JSON.stringify(METHODS));}
 return {RULE,CASE,REF,METHODS,choices,hypotheses,available};
})();
if(typeof module!=='undefined')module.exports=CaseRegistry;
