'use strict';
// Prevent stale clinical tabs from overwriting a reset or another tab's work.
const ClinicalGuard=(()=>{
 const LEGACY='genesis.journey.r26.v1',HBB='genesis.clinical.v2',EXTRA='genesis.clinical.m3',keys=[HBB,EXTRA];
 function identity(raw){try{const d=JSON.parse(raw);if(d?.version!==1||!Array.isArray(d.parents)||d.parents.length!==2||!Array.isArray(d.seeds)||d.seeds.length!==2||new Set(d.seeds).size!==2||d.seeds.some(s=>typeof s!=='string'||!/^[0-9a-f]{32}$/.test(s))||d.parents.some(s=>typeof s!=='string'))return null;return JSON.stringify([d.parents,d.seeds]);}catch{return null;}}
 function create(storage){let family=null,expected={},active=false;return {
  capture(){family=identity(storage.getItem(LEGACY));if(!family)throw Error('Família original indisponível.');expected=Object.fromEntries(keys.map(k=>[k,storage.getItem(k)]));active=true;},
  valid(){if(!active)return false;try{return identity(storage.getItem(LEGACY))===family&&keys.every(k=>storage.getItem(k)===expected[k]);}catch{return false;}},
  read(k){if(!keys.includes(k))throw Error('Chave inválida.');return expected[k];},
  write(k,value){if(!keys.includes(k)||!this.valid())return false;try{storage.setItem(k,value);expected[k]=value;return true;}catch{return false;}},
  relevant(k){return k===null||k===LEGACY||keys.includes(k);}
 };}
 return {create,identity,LEGACY,HBB,EXTRA};
})();
if(typeof module!=='undefined')module.exports=ClinicalGuard;
