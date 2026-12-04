'use strict';
const Art=(()=>{const svg=(view,body)=>`<svg xmlns="http://www.w3.org/2000/svg" viewBox="${view}" aria-hidden="true">${body}</svg>`;
 function dna(){let lines='';for(let i=0;i<12;i++){let y=20+i*18,x=75*Math.cos(i*Math.PI/5.5);lines+=`<path d="M${155-x} ${y}H${155+x}" stroke="${i%2?'#e0b77f':'#c7948f'}" stroke-width="4" stroke-linecap="round"/>`;}
  return svg('0 0 310 240',`${lines}<path d="M230 20C230 80 80 80 80 119S230 180 230 218M80 20C80 80 230 80 230 119S80 180 80 218" fill="none" stroke="#a5ded1" stroke-width="8" stroke-linecap="round"/>`);}
 return {dna};
})();
