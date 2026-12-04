'use strict';
// Qualitative visual models only: no measured flow, kinetics or clinical prediction.
const LivingLab=(()=>{
 const kinds=['rbc','wbc','platelet'];
 const info={rbc:['Hemácia','Transporta oxigênio. Sua forma bicôncava aumenta a área de troca; a célula madura não tem núcleo.'],wbc:['Leucócito','Participa da defesa do organismo. O exemplo representa um leucócito nucleado, não todos os tipos.'],platelet:['Plaqueta','Fragmento celular que participa da hemostasia. Não é uma hemácia pequena.']};
 function field(seed=17){let s=seed>>>0;const rand=()=>((s=(Math.imul(s,1664525)+1013904223)>>>0)/4294967296);return Array.from({length:48},(_,i)=>{let z=rand();return {kind:i===8?'wbc':i===13||i===22?'platelet':'rbc',x:Math.round(rand()*720-60),y:Math.round(45+rand()*245),z,w:Math.round(55+z*85),angle:Math.round(rand()*160-80),period:Math.round(14+rand()*8+(1-z)*12),delay:Math.round(rand()*-20)};}).sort((a,b)=>a.z-b.z);}
 // Explicit paths for test transport and offline assets.
 const rbc=(w)=>`<image href="/visual/erythrocyte.png" x="${-w/2}" y="${-w*.34}" width="${w}" height="${w*.68}"/>`;
 const platelet=w=>`<image href="/visual/platelet-rest.png" x="${-w/2}" y="${-w/2}" width="${w}" height="${w}"/>`;
 const wbc=w=>`<g transform="scale(${w/100})"><circle r="45" fill="url(#whiteCell)" stroke="#dfcadb" stroke-width="1.5"/><path d="M-22 -18 C-44 0 -14 26 0 9 C15 35 42 10 22 -10 C18 -36 -12 -35 -22 -18Z" fill="#68547e" stroke="#a18ab1" stroke-width="3"/><g fill="#e5c7d1" opacity=".5"><circle cx="-30" cy="17" r="3"/><circle cx="16" cy="-30" r="4"/><circle cx="28" cy="22" r="3"/></g></g>`;
 function cell(kind,w){return kind==='rbc'?rbc(w):kind==='wbc'?wbc(w):platelet(w);}
 function svg(kind='rbc'){if(!kinds.includes(kind))throw Error('Estrutura inválida');return `<svg viewBox="0 0 600 355" role="img" aria-label="Campo sanguíneo animado, ${info[kind][0]} em destaque"><defs><radialGradient id="flowBg"><stop stop-color="#70363a"/><stop offset=".72" stop-color="#371d2b"/><stop offset="1" stop-color="#170f20"/></radialGradient><radialGradient id="whiteCell" cx=".3" cy=".25"><stop stop-color="#fff3e7"/><stop offset=".7" stop-color="#cbb1c6"/><stop offset="1" stop-color="#77687f"/></radialGradient><clipPath id="flowClip"><rect x="0" y="0" width="600" height="355" rx="12"/></clipPath></defs><g clip-path="url(#flowClip)"><rect width="600" height="355" fill="url(#flowBg)"/><path d="M-20 50 Q300 -55 620 36 M-20 302 Q300 410 620 298" stroke="#b26767" opacity=".35" stroke-width="35" fill="none"/><g opacity=".2" stroke="#e2a692" fill="none"><path d="M0 95Q240 20 600 76M0 283Q240 355 600 280"/></g>${field().map(p=>`<g transform="translate(${p.x} ${p.y})" opacity="${(.25+p.z*.48).toFixed(2)}"><g class="flow-particle" style="--period:${p.period}s;--delay:${p.delay}s;--travel:800px"><g transform="rotate(${p.angle})">${cell(p.kind,p.kind==='platelet'?p.w*.42:p.w)}</g></g></g>`).join('')}<circle cx="285" cy="167" r="76" fill="#231324" opacity=".8"/><circle cx="285" cy="167" r="75" fill="none" stroke="#f8cf86" stroke-dasharray="3 7" stroke-width="2"/><g transform="translate(285 167)"><g class="flow-focus-cell">${cell(kind,kind==='rbc'?144:kind==='wbc'?126:90)}</g></g><path d="M350 115L400 72H558" fill="none" stroke="#f8cf86" stroke-width="1.5"/><text x="556" y="62" text-anchor="end" fill="#ffe8b9" font-size="18" font-weight="700">${info[kind][0]}</text><text x="20" y="335" font-size="14" fill="#f1c9c3">Fluxo ilustrativo · foco estabilizado</text></g></svg>`;}
 function pharma(state,people,i){if(![0,1].includes(i)||!Journey.conclusion(state,people))throw Error('Investigue as duas amostras primeiro.');const p=people[i],o=Journey.observation(state,p);return {name:p.name,alleles:o.alleles,classification:o.class,activation:PublicLab.functional(o.class)};}
 // Original, schematic anterior liver silhouette. Metabolic branches are
 // outside the organ: the lobe boundary does not partition enzyme pathways.
 function liverSvg(){return `<svg viewBox="0 0 760 325" role="img" aria-label="Vista anterior ilustrativa do fígado, seguida de esquema de duas rotas metabólicas do clopidogrel; sem proporções quantitativas">
 <defs>
 <radialGradient id="r62-liver" cx=".32" cy=".23" r=".9"><stop stop-color="#da9c85"/><stop offset=".32" stop-color="#b86d60"/><stop offset=".72" stop-color="#87424a"/><stop offset="1" stop-color="#502d3b"/></radialGradient>
 <radialGradient id="r62-left-lobe" cx=".17" cy=".22" r=".94"><stop stop-color="#cf927c"/><stop offset=".46" stop-color="#b36a60"/><stop offset="1" stop-color="#713b49"/></radialGradient>
 <linearGradient id="r62-gall" x2=".8" y2="1"><stop stop-color="#a8c590"/><stop offset="1" stop-color="#486c58"/></linearGradient>
 <marker id="r62-arrow" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto"><path d="M0 0L10 5L0 10Z" fill="#90bfb3"/></marker>
 </defs>
 <g font-family="inherit">
 <text x="28" y="28" fill="#f5cba6" font-size="15" font-weight="750" letter-spacing="1.3">01 · ÓRGÃO</text>
 <text x="416" y="28" fill="#f5cba6" font-size="15" font-weight="750" letter-spacing="1.3">02 · TRANSFORMAÇÃO</text>
 <ellipse cx="197" cy="256" rx="143" ry="15" fill="#190d18" opacity=".26"/><path d="M173 219C168 233 167 254 177 260C190 266 196 245 192 230L187 212Z" fill="url(#r62-gall)" stroke="#99bba2" stroke-width="1.5"/>
 <path d="M37 150C28 113 45 83 77 65C115 40 180 40 220 56C244 66 267 69 294 70C329 71 360 65 371 78C379 89 355 113 334 128C300 152 263 169 229 190C190 218 148 250 101 251C65 250 48 229 39 201C32 180 32 161 37 150Z" fill="url(#r62-liver)" stroke="#e5ab99" stroke-width="2.2"/>
 <path d="M228 59C257 72 284 73 311 69C340 66 362 68 371 78C379 89 355 113 334 128C300 152 263 169 229 190L219 197C216 161 221 108 228 59Z" fill="url(#r62-left-lobe)"/>
 <path d="M228 59C215 102 214 153 219 197" fill="none" stroke="#edc3ad" stroke-width="2.5" opacity=".46"/>
 <path d="M48 137C56 93 96 67 149 61C180 57 202 60 215 66" fill="none" stroke="#ffdbc0" stroke-width="4" stroke-linecap="round" opacity=".24"/>
 <path d="M63 216C93 244 138 238 182 212" fill="none" stroke="#64303d" stroke-width="4" opacity=".52" stroke-linecap="round"/>
 <g font-size="16" fill="#fff3e6" font-weight="700"><text x="78" y="137">Lobo direito</text><text x="253" y="106">Lobo</text><text x="253" y="130">esquerdo</text></g>
 <path d="M178 259L161 279H100" fill="none" stroke="#9bb7a0" stroke-width="1.5"/><text x="28" y="298" fill="#d4dfce" font-size="15">Vesícula biliar</text>
 <text x="201" y="298" fill="#f1c8b5" font-size="14">Vista anterior · esquemática</text>
 <path d="M392 48V282" stroke="#b98e80" stroke-opacity=".42" stroke-dasharray="4 6"/>
 <rect x="424" y="47" width="308" height="56" rx="12" fill="#e8ded0"/><text x="578" y="67" text-anchor="middle" font-size="19" fill="#233b40" font-weight="750">Clopidogrel</text><text x="578" y="91" text-anchor="middle" font-size="14" fill="#405458">Pró-fármaco</text>
 <path d="M578 105V125H498V149" stroke="#90bfb3" stroke-width="2.5" fill="none" marker-end="url(#r62-arrow)"/>
 <path d="M578 125H655V149" stroke="#90bfb3" stroke-width="2.5" fill="none" marker-end="url(#r62-arrow)"/><rect x="417" y="152" width="160" height="96" rx="12" fill="#284e4a" stroke="#8ec7b2" stroke-width="1.4"/>
 <text x="497" y="173" text-anchor="middle" fill="#bdebd7" font-size="16" font-weight="750">Bioativação</text><text x="497" y="195" text-anchor="middle" fill="#e7f0e8" font-size="14">Enzimas CYP</text><text x="497" y="216" text-anchor="middle" fill="#e7f0e8" font-size="14">2 etapas</text><text x="497" y="238" text-anchor="middle" fill="#f4d69c" font-size="14" font-weight="750">Metabólito ativo</text>
 <rect x="587" y="152" width="151" height="96" rx="12" fill="#423b43" stroke="#b39ba8" stroke-width="1.4"/>
 <text x="662" y="173" text-anchor="middle" fill="#eedde6" font-size="16" font-weight="750">Inativação</text><text x="662" y="198" text-anchor="middle" fill="#e4d9df" font-size="14">Esterases</text><text x="662" y="238" text-anchor="middle" fill="#e4d9df" font-size="14" font-weight="750">Produto inativo</text>
 <text x="577" y="278" text-anchor="middle" fill="#e5c9b8" font-size="14">Rotas qualitativas · sem proporções</text>
 </g></svg>`;}
 const pharmaSteps=['Fígado','Gene e enzimas','Metabólito','Plaqueta'];
 function pharmaCopy(m,k){return [ ['O medicamento passa pelo fígado','O clopidogrel precisa ser transformado. Esterases participam da inativação; enzimas CYP, incluindo CYP2C19, da bioativação. Essas rotas não correspondem a lobos distintos.'],['O gene influencia a transformação',`${m.name} · ${m.alleles} · perfil ${m.classification}. CYP2C19 participa da ativação junto a outras enzimas. Formação prevista: ${m.activation}.`],['Uma transformação química','As estruturas representam o clopidogrel, um intermediário e o metabólito ativo. O percurso é qualitativo, não uma medida de concentração.'],['O alvo está na plaqueta','O metabólito ativo inibe a via P2Y12, reduzindo a ativação mediada por ADP. O modelo de receptor é uma referência, não a resposta medida deste irmão.'] ][k];}
 return {kinds,info,field,svg,liverSvg,pharma,pharmaSteps,pharmaCopy};
})();
if(typeof module!=='undefined')module.exports=LivingLab;
