'use strict';
// Qualitative, independent reference. Never receives a specimen or writes a result.
const ABOSurface=(()=>{
 const groups=['A','B','AB','O'], reagents=['A','B'];
 const blank=(group='A',reagent='A')=>{if(!groups.includes(group)||!reagents.includes(reagent))throw Error('Referência inválida');return {group,reagent,applied:false}};
 function apply(s,event){if(!s||!groups.includes(s.group)||!reagents.includes(s.reagent)||typeof s.applied!=='boolean')throw Error('Estado inválido');if(event.type==='group')return blank(event.value,s.reagent);if(event.type==='reagent')return blank(s.group,event.value);if(event.type==='toggle')return {...s,applied:!s.applied};throw Error('Ação inválida');}
 function inspect(s){const antigens=s.group==='O'?['H']:s.group==='AB'?['A','B']:[s.group];const match=antigens.includes(s.reagent);return {antigens,match,bound:s.applied&&match};}
 // SNFG terminal determinants, not an atomic structure or a complete glycan.
 function glycan(kind,x,y){const c={gal:'#ffd747',galnac:'#ffd747',fuc:'#eb4f4a',glcnac:'#3697db'};let out=`<g transform="translate(${x} ${y})" stroke="#223d43" stroke-width="2.6"><path d="M0 105V77 M0 77V43 M0 43L35 18" fill="none" stroke-linecap="round"/><rect x="-11" y="66" width="22" height="22" rx="1" fill="${c.glcnac}"/><circle cy="43" r="12" fill="${c.gal}"/><path d="M35 5 47 26 23 26Z" fill="${c.fuc}"/>`;
 if(kind!=='H'){out+=`<path d="M0 43V10" fill="none"/>${kind==='A'?`<rect x="-12" y="-2" width="24" height="24" rx="1" fill="${c.galnac}"/>`:`<circle cy="10" r="12" fill="${c.gal}"/>`}`;}
 return out+`</g>`;}
 return {groups,reagents,blank,apply,inspect,glycan};
})();
if(typeof module!=='undefined')module.exports=ABOSurface;
