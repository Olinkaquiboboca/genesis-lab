'use strict';
/* Optional, finite branches. These responses do not alter any experiment state. */
const MissionDialogue=(()=>{
 const topics=Object.freeze({
  welcome:['O que as placas mostram?','São pistas fictícias do DNA dos pais. Juntando as duas, podemos formar irmãos.'],
  family:['Por que irmãos podem ser diferentes?','Cada irmão recebe uma combinação de instruções dos pais. Algumas coincidem, outras não.'],
  blood:['O que tem nessa pipeta?','Um reagente com anticorpos. Se reconhecer a marca certa, pode ligar as hemácias umas às outras.'],
  medicine:['Por que o fígado?','O clopidogrel precisa ser transformado. O fígado participa dessa transformação antes de ele agir nas plaquetas.'],
  dna:['Por que ler o DNA?','O DNA traz instruções para fabricar enzimas. Algumas versões podem mudar a transformação do remédio.'],
  bloodResult:['Isso basta para uma transfusão?','Ainda não! O tipo ABO é uma pista. Outros testes de compatibilidade também são necessários.'],
  medicineResult:['O remédio vai funcionar igual?','Não podemos garantir. O DNA ajuda a prever uma parte da resposta, mas não mede o efeito no paciente.'],
  decision:['Só o DNA basta?','Não! O DNA é uma pista. A saúde, outros medicamentos e o ambiente também importam.']
 });
 const understood='Ótimo! Agora é com você.';
 function topic(scene,phase,hasResult){if(scene==='welcome')return 'welcome';if(scene==='family')return 'family';if(scene==='abo')return phase==='done'?'bloodResult':'blood';if(scene==='experiment')return hasResult?'medicineResult':phase==='read'?'dna':'medicine';if(scene==='summary'&&!hasResult)return 'decision';return null;}
 return {topics,understood,topic};
})();
if(typeof module!=='undefined')module.exports=MissionDialogue;
