'use strict';
/* R64: original, low-poly educational liver surface. No patient or scan data.
   Coordinates: x toward anatomical left, y superior, z anterior.
   A single closed, asymmetric organ; gallbladder is a separate schematic mesh.
   References: NCBI Bookshelf NBK500014; PMC4038911; DailyMed clopidogrel.
   This is NOT a segmented anatomical atlas or a metabolic simulation. */
const LiverLab=(()=>{
 const TAU=2*Math.PI;
 const sections=[[-2.05,-.10,0,0,.02],[-1.90,-.06,.58,.40,.02],[-1.55,-.05,.97,.67,0],[-1.03,.01,1.05,.78,-.05],[-.45,.05,.97,.77,-.06],[.05,.17,.76,.62,-.07],[.43,.27,.56,.47,-.07],[.90,.34,.44,.34,-.04],[1.40,.40,.30,.22,0],[1.78,.40,.14,.09,.01],[1.94,.40,0,0,.02]];
 function interp(x,k){let i=0;while(i<sections.length-2&&x>sections[i+1][0])i++;let a=sections[i],b=sections[i+1],p=sections[Math.max(0,i-1)],q=sections[Math.min(sections.length-1,i+2)],dx=b[0]-a[0],t=Math.max(0,Math.min(1,(x-a[0])/dx)),m=(b[k]-p[k])/(b[0]-p[0])*dx,n=(q[k]-a[k])/(q[0]-a[0])*dx;return (2*t**3-3*t*t+1)*a[k]+(t**3-2*t*t+t)*m+(-2*t**3+3*t*t)*b[k]+(t**3-t*t)*n;}
 function organ(t,p){let x=-.055-1.995*Math.cos(t),y=interp(x,1),h=Math.max(0,interp(x,2)),d=Math.max(0,interp(x,3)),z=interp(x,4),c=Math.cos(p),s=Math.sin(p);let groove=.065*Math.exp(-((x-.12)**2)/.018)*Math.max(0,s);return [x,y+h*c,z+d*s*(1-.16*Math.max(0,-c))-groove*Math.sin(t)];}
 function gall(t,p){let s=Math.sin(t),c=Math.cos(t),r=s*(1-.24*c);return [-.40+.155*r*Math.cos(p)+.09*c,-.77+.43*c,-.42+.19*r*Math.sin(p)-.05*c];}
 // Unique poles and wrapped rings: no duplicated seam or degenerate pole faces.
 function surface(point,rows,cols){let vs=[],ix=[],sub=(a,b)=>a.map((v,i)=>v-b[i]),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],norm=a=>{let l=Math.hypot(...a)||1;return a.map(v=>v/l);};function add(t,p,n){vs.push(...point(t,p),...n);}let axis=norm(sub(point(Math.PI,0),point(0,0)));add(0,0,axis.map(v=>-v));for(let i=1;i<rows;i++){let t=Math.PI*i/rows;for(let j=0;j<cols;j++){let p=TAU*j/cols,dt=sub(point(t+.0001,p),point(t-.0001,p)),dp=sub(point(t,p+.0001),point(t,p-.0001)),n=norm(cross(dt,dp)),rad=sub(point(t,p),point(t,p+Math.PI));if(n.reduce((s,v,k)=>s+v*rad[k],0)<0)n=n.map(v=>-v);add(t,p,n);}}let end=vs.length/6;add(Math.PI,0,axis);for(let j=0;j<cols;j++){let k=(j+1)%cols;ix.push(0,1+j,1+k);for(let i=0;i<rows-2;i++){let a=1+i*cols+j,b=1+i*cols+k,c=a+cols,d=b+cols;ix.push(a,c,b,b,c,d);}ix.push(end,1+(rows-2)*cols+k,1+(rows-2)*cols+j);} // Orient every face according to its vertex normals.
 for(let i=0;i<ix.length;i+=3){let a=ix[i]*6,b=ix[i+1]*6,c=ix[i+2]*6,ab=[vs[b]-vs[a],vs[b+1]-vs[a+1],vs[b+2]-vs[a+2]],ac=[vs[c]-vs[a],vs[c+1]-vs[a+1],vs[c+2]-vs[a+2]],n=cross(ab,ac);if(n.reduce((s,v,j)=>s+v*(vs[a+3+j]+vs[b+3+j]+vs[c+3+j]),0)<0)[ix[i+1],ix[i+2]]=[ix[i+2],ix[i+1]];}
 return {vertices:new Float32Array(vs),indices:new Uint16Array(ix)};}
 function geometry(){return {meshes:{liver:surface(organ,44,48),gallbladder:surface(gall,24,24)},objects:[{kind:'liver',id:1,p:[0,0,0],rx:0,ry:0,s:1,focus:true,color:[.65,.29,.24]},{kind:'gallbladder',id:2,p:[0,0,0],rx:0,ry:0,s:1,focus:true,color:[.36,.48,.24]}]};}
 const anterior={yaw:0,pitch:.12,distance:4.4,target:[-.06,-.05,0]},inferior={yaw:.20,pitch:-.6,distance:4.4,target:[-.06,-.05,0]};
 return {geometry,anterior,inferior};
})();
if(typeof module!=='undefined')module.exports=LiverLab;
