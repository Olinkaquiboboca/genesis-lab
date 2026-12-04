'use strict';
/* Presentation only: never changes the evidence ledger. */
const Discovery=(()=>{
 const choices=['same','reduced'];
 const phase=(p,guess)=>!p?.blocked?'none':p.adp?'result':choices.includes(guess)?'test':'predict';
 const feedback=g=>g==='reduced'?'Sua previsão coincidiu com o modelo.':g==='same'?'Compare com sua previsão: em B, a via foi inibida.':'Compare as duas referências.';
 return {phase,feedback,accept:g=>choices.includes(g)?g:null};
})();
if(typeof module!=='undefined')module.exports=Discovery;
