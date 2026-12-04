'use strict';
// Text-only M2 pilot; M5 connects these cues to Nexo's existing rig, voice and sound.
const CaseDialogue={hbb(s){
 if(CaseSession.complete(s))return 'Você vinculou as pistas ao cuidado de cada pessoa. O painel não mede sintomas ou gravidade.';
 if(!s.people.every(p=>ClinicalLedger.find(s,p.id,'hemoglobin.pattern')))return 'As hemoglobinas carregam oxigênio. Primeiro, vamos descobrir quais tipos esperamos encontrar nos irmãos.';
 if(!s.demonstrated)return 'Agora observe por que a HbS pode modificar a forma da hemácia.';
 if(CaseSession.needsReference(s)&&!s.reference)return 'As duas pistas mostram AA. Vamos conhecer uma referência independente, sem mudar a família.';
 if(!CaseSession.all(s,'dna.HBB'))return 'Consulte o HBB para relacionar as hemoglobinas à herança.';
 return 'Qual interpretação é sustentada pelas pistas de cada pessoa?';
}};
