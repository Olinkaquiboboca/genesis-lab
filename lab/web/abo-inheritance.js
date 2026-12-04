'use strict';
// Ordinary ABO inheritance, separate from specimen records. Each cell represents
// one pairing of parental copy indices, even when the alleles are identical.
const ABOInheritance=(()=>{
 const alleles=['A','B','O'],groups=['A','B','AB','O'];
 const valid=a=>Array.isArray(a)&&a.length===2&&a.every(x=>alleles.includes(x));
 function group(a){if(!valid(a))throw Error('Alelos ABO inválidos.');const [x,y]=a;return x===y?x:x==='O'?y:y==='O'?x:'AB';}
 function cross(father,mother){if(!valid(father)||!valid(mother))throw Error('Progenitores inválidos.');let cells=[],counts=Object.fromEntries(groups.map(g=>[g,0]));for(let i=0;i<2;i++)for(let j=0;j<2;j++){const pair=[father[i],mother[j]],g=group(pair);cells.push({i,j,pair,group:g});counts[g]++;}return {cells,counts};}
 function trace(p,father,mother){const origins=p?.origins?.ABO;if(!Array.isArray(origins)||origins.length!==2)throw Error('Origem indisponível.');const f=origins.find(x=>x.origin==='paterna'),m=origins.find(x=>x.origin==='materna');const c=cross(father,mother).cells.find(c=>c.i===f?.copy_index&&c.j===m?.copy_index);if(!c||c.pair[0]!==f.allele||c.pair[1]!==m.allele||!valid(p.panel?.ABO)||[...c.pair].sort().join()!==[...p.panel.ABO].sort().join()||f.parent_id!==p.family?.father||m.parent_id!==p.family?.mother)throw Error('Origem inconsistente.');return c;}
 return {groups,group,cross,trace};
})();
if(typeof module!=='undefined')module.exports=ABOInheritance;
