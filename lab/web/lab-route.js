'use strict';
/* Session-local bookmarks. Read-only exploration, never creates clinical evidence. */
const LabRoute=(()=>{
 const clone=x=>x==null?null:JSON.parse(JSON.stringify(x));
 const routes=['scales','pharma'];
 function available(e){return {family:!!e.family,scales:!!e.family&&!!e.abo,pharma:!!e.family&&!!e.cyp};}
 function create(){let slots={},individual={};return {
  remember(route,point){if(!routes.includes(route)||!point||![0,1].includes(point.person)||!Number.isInteger(point.step)||point.step<0||point.step>=(route==='scales'?8:4))throw Error('Percurso inválido');slots[route]=clone(point);individual[route+":"+point.person]=clone(point);},
  resume(route,e,person=0){if(!available(e)[route]||!routes.includes(route))return null;return clone(slots[route])||{person:[0,1].includes(person)?person:0,step:0};},
  peek(route){return clone(slots[route]);},peekPerson(route,person){return clone(individual[route+":"+person]);},resumePerson(route,e,person){if(!available(e)[route]||!routes.includes(route)||![0,1].includes(person))return null;return clone(individual[route+":"+person])||{person,step:0};},reset(){slots={};individual={};}
 };}
 return {create,available};
})();
if(typeof module!=='undefined')module.exports=LabRoute;
