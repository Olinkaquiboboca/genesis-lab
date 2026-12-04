'use strict';
const assert=require('node:assert/strict'),fs=require('node:fs'),M=require('../lab/web/mission');
for(const r of ['A','B']){const y=M.reactionArt(r,true),n=M.reactionArt(r,false);assert.match(y,/r90-bridge/);assert.doesNotMatch(n,/r90-bridge/);assert.match(n,/r90-search/);assert.equal((y.match(/r90-cell/g)||[]).length,2);assert.equal((n.match(/r90-cell/g)||[]).length,2);}
for(const i of [0,1]){assert.doesNotMatch(M.liverArt(i,false),/r90-route-particles/);assert.match(M.liverArt(i,true),/r90-path-active/);assert.match(M.liverArt(i,true),/r90-path-inactive/);}
assert.match(M.plateletArt(),/Sem forma ativa/);assert.match(M.plateletArt(),/Com forma ativa/);assert.match(M.plateletArt(),/Não dissolve coágulos existentes/);
const app=fs.readFileSync('lab/web/app.js','utf8'),manifest=require('../lab/assets/nexo/manifest.json');for(const text of ['Encontramos o mesmo tipo ABO! Ainda precisamos verificar outras pistas.','Encontramos tipos ABO diferentes! Mesmos pais, combinações diferentes.','Primeira pista anotada! Agora leia o DNA do outro irmão para comparar.']){assert.ok(app.includes(text));assert.ok(manifest[text]);}
assert.match(app,/replay-transformation/);const css=fs.readFileSync('lab/web/style.css','utf8');assert.match(css,/prefers-reduced-motion:reduce\)\{\.r90-replay\{display:none/);console.log('R90: 27 asserções aprovadas');
