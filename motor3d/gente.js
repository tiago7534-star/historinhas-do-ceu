import * as THREE from 'three';
const v1=new THREE.Vector3(),v2=new THREE.Vector3(),q1=new THREE.Quaternion(),q2=new THREE.Quaternion();
const RUIDO=`
float h31(vec3 p){p=fract(p*.1031);p+=dot(p,p.zyx+31.32);return fract((p.x+p.y)*p.z);}
float vn(vec3 p){vec3 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x),f.y),f.z);}`;
function comRestPos(m,frag,extra=''){ // passa a posição de repouso ao fragmento
  m.onBeforeCompile=s=>{
    s.vertexShader=s.vertexShader.replace('#include <common>','#include <common>\nvarying vec3 vR;attribute float extra;varying float vE;').replace('#include <begin_vertex>','#include <begin_vertex>\nvR=position;vE=extra;');
    s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vR;varying float vE;'+RUIDO);
    for(const [a,b] of frag) s.fragmentShader=s.fragmentShader.replace(a,b);
  }; m.customProgramCacheKey=()=>JSON.stringify(frag); return m; }
const BUMP=(f,k)=>['#include <normal_fragment_maps>',`#include <normal_fragment_maps>
 {vec3 dx=dFdx(-vViewPosition),dy=dFdy(-vViewPosition);float hh=${f};vec2 dh=vec2(dFdx(hh),dFdy(hh))*${k};vec3 r1=cross(dy,normal),r2=cross(normal,dx);float dt=dot(dx,r1);
 normal=normalize(abs(dt)*normal-sign(dt)*(dh.x*r1+dh.y*r2));}`];
// luz que atravessa a pele (aproximação): suaviza a sombra com vermelho
const SSS=['#include <lights_fragment_end>',`#include <lights_fragment_end>
#if NUM_DIR_LIGHTS>0
 {float nl=dot(normal,directionalLights[0].direction);float w=smoothstep(-.45,.25,nl)*(1.-smoothstep(.0,.55,nl));reflectedLight.directDiffuse+=diffuseColor.rgb*directionalLights[0].color*w*vec3(.095,.030,.016);}
#endif`];
const MAT={
 pele:()=>comRestPos(new THREE.MeshPhysicalMaterial({vertexColors:true,roughness:.52,specularIntensity:.55,sheen:.25,sheenRoughness:.5,sheenColor:'#ff9d80'}),[SSS,BUMP('vn(vR*420.)*.6+vn(vR*900.)*.4','.00035'),['#include <roughnessmap_fragment>','#include <roughnessmap_fragment>\nroughnessFactor*=.88+.3*vn(vR*160.);'],['#include <color_fragment>','#include <color_fragment>\ndiffuseColor.rgb*=.95+.09*vn(vR*130.)+.03*vn(vR*500.);']]),
 fio:()=>comRestPos(new THREE.MeshPhongMaterial({vertexColors:true,specular:'#2e2620',shininess:22,side:THREE.DoubleSide}),[['#include <emissivemap_fragment>','#include <emissivemap_fragment>\ntotalEmissiveRadiance+=diffuseColor.rgb*(.42+.30*normal.y);']]),
 roupa:()=>comRestPos(new THREE.MeshStandardMaterial({vertexColors:true,roughness:.92,side:THREE.DoubleSide}),[BUMP('vn(vR*vec3(60.,26.,60.))*2.4+vn(vR*260.)*.5+vn(vR*700.)*.25','.0011'),['#include <color_fragment>','#include <color_fragment>\ndiffuseColor.rgb*=.86+.20*vn(vR*34.)+.08*vn(vR*300.);']]),
 manto:()=>comRestPos(new THREE.MeshStandardMaterial({vertexColors:true,roughness:.88,side:THREE.DoubleSide}),[BUMP('vn(vR*70.)*2.2+vn(vR*240.)*.7','.0011'),['#include <color_fragment>','if(abs(vE)>1.)discard;\n#include <color_fragment>\ndiffuseColor.rgb*=.86+.2*vn(vR*34.);if(abs(vE)>.9)diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.75,.6,.3),.75);']]),
 dente:()=>comRestPos(new THREE.MeshStandardMaterial({vertexColors:true,roughness:.25}),[]),
};
MAT.boca=()=>comRestPos(new THREE.MeshBasicMaterial({vertexColors:true}),[]);MAT.faixa=MAT.roupa; MAT.laco=MAT.roupa; MAT.cabelo=MAT.fio; MAT.barba=MAT.fio; MAT.cilio=()=>comRestPos(new THREE.MeshStandardMaterial({vertexColors:true,roughness:.6,side:THREE.DoubleSide,transparent:true,opacity:.6,depthWrite:false}),[]);
function texIris(cor){ const c=document.createElement('canvas');c.width=c.height=512;const g=c.getContext('2d');g.fillStyle='#EFE9E2';g.fillRect(0,0,512,512);
  const gr=g.createRadialGradient(256,256,120,256,256,256);gr.addColorStop(0,'rgba(200,120,100,0)');gr.addColorStop(1,'rgba(190,95,80,.5)');g.fillStyle=gr;g.fillRect(0,0,512,512);
  const R=112;const C=new THREE.Color(cor);g.beginPath();g.arc(256,256,R,0,7);g.fillStyle=cor;g.fill();
  let s=5;const r=()=>(s=s*16807%2147483647)/2147483647;
  for(let i=0;i<260;i++){const a=r()*6.283,a2=a+(r()-.5)*.12,l=.75+r()*.7,d=C.clone().multiplyScalar(l*1.25);g.strokeStyle='#'+d.getHexString();g.globalAlpha=.55;g.lineWidth=1.6;g.beginPath();g.moveTo(256+Math.cos(a)*44,256+Math.sin(a)*44);g.lineTo(256+Math.cos(a2)*R*(.8+.18*r()),256+Math.sin(a2)*R*(.8+.18*r()));g.stroke();}
  g.globalAlpha=1;const l=g.createRadialGradient(256,256,R*.72,256,256,R*1.1);l.addColorStop(0,'rgba(20,10,5,0)');l.addColorStop(.75,'rgba(20,10,5,.8)');l.addColorStop(1,'rgba(20,10,5,0)');g.fillStyle=l;g.beginPath();g.arc(256,256,R*1.1,0,7);g.fill();
  const p=g.createRadialGradient(256,256,38,256,256,50);p.addColorStop(0,'#060403');p.addColorStop(1,'rgba(6,4,3,0)');g.fillStyle=p;g.beginPath();g.arc(256,256,50,0,7);g.fill();
  const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t;}
const CA={},GE={};const TX={};
export async function carregar(nome,scene,tinta={}){
  const c_=CA[nome]??=[await(await fetch(`gente_${nome}.json`)).json(),await(await fetch(`gente_${nome}.bin`)).arrayBuffer()];const M=c_[0],B=c_[1];
  const g=new THREE.Group();scene.add(g);
  const bones=M.ossos.map(o=>{const b=new THREE.Bone();b.name=o.n;return b;});
  M.ossos.forEach((o,i)=>{const p=o.p==null?[0,0,0]:M.ossos[o.p].x;bones[i].position.set(o.x[0]-p[0],o.x[1]-p[1],o.x[2]-p[2]);(o.p==null?g:bones[o.p]).add(bones[i]);});
  g.updateMatrixWorld(true);const sk=new THREE.Skeleton(bones);const O=Object.fromEntries(bones.map(b=>[b.name,b])),X=Object.fromEntries(M.ossos.map(o=>[o.n,new THREE.Vector3(...o.x)]));
  const malhas=[];
  for(const [ip,p] of M.partes.entries()){let ge=GE[nome+ip];if(!ge){ge=GE[nome+ip]=new THREE.BufferGeometry();const f=(o,n,k)=>new THREE.BufferAttribute(new Float32Array(B,o,n*k),k);
    ge.setAttribute('position',f(p.P,p.n,3));ge.setAttribute('normal',f(p.N,p.n,3));ge.setAttribute('color',f(p.c,p.n,3));ge.setAttribute('skinWeight',f(p.x,p.n,4));ge.setAttribute('skinIndex',new THREE.BufferAttribute(new Uint16Array(B,p.i,p.n*4),4));
    ge.setAttribute('extra',p.e!==undefined?f(p.e,p.n,1):new THREE.BufferAttribute(new Float32Array(p.n),1));ge.setIndex(new THREE.BufferAttribute(new Uint32Array(B,p.T,p.t),1));
    if(p.m){ge.morphAttributes.position=p.m.map(o=>f(o,p.n,3));ge.morphTargetsRelative=true;}}
    const m=new THREE.SkinnedMesh(ge,MAT[p.tipo]());if(tinta[p.tipo])m.material.color.set(tinta[p.tipo]);m.bind(sk,new THREE.Matrix4());m.userData.t=p.tipo;m.frustumCulled=false;m.castShadow=p.tipo!=='cilio'&&p.tipo!=='dente'&&p.tipo!=='boca';m.receiveShadow=true;if(p.tipo==='cabelo'||p.tipo==='barba'){m.onBeforeShadow=()=>ge.setDrawRange(0,Math.floor(p.t/9)*3);m.onAfterShadow=()=>ge.setDrawRange(0,Infinity);}g.add(m);malhas.push(m);}
  const tx=TX[M.iris]??=texIris(M.iris);const lv=nome.endsWith('_l');const olhos=M.olhos.map((c,i)=>{const e=new THREE.Group();e.position.set(...c).sub(X.head);O.head.add(e);
    const ge=new THREE.SphereGeometry(M.raio,lv?16:40,lv?12:28);ge.rotateX(Math.PI/2);const uv=ge.attributes.uv,po=ge.attributes.position;for(let k=0;k<uv.count;k++){uv.setXY(k,.5+po.getX(k)/M.raio*.46,.5+po.getY(k)/M.raio*.46);}
    e.add(new THREE.Mesh(ge,new THREE.MeshPhysicalMaterial({map:tx,roughness:.22,clearcoat:1,clearcoatRoughness:.03})));return e;});
  const P={g,O,X,M,olhos,malhas,seed:0};
  // direção de um osso (de -> filho) apontada para um vetor no espaço do personagem
  const rest=(a,b)=>X[b].clone().sub(X[a]).normalize();
  P.aponta=(osso,filho,dir,torce=0)=>{const b=O[osso];g.updateMatrixWorld(true);b.parent.getWorldQuaternion(q1);g.getWorldQuaternion(q2);q1.premultiply(q2.invert());const d=v1.set(...dir).normalize().applyQuaternion(q1.clone().invert());const r=rest(osso,filho);b.quaternion.setFromUnitVectors(r,d);if(torce)b.quaternion.multiply(new THREE.Quaternion().setFromAxisAngle(r,torce));};
  P.braco=(lado,bra,ante,mao=null,tm=0)=>{const s=lado;P.aponta('clavicle.'+s,'shoulder01.'+s,[X['shoulder01.'+s].x-X['clavicle.'+s].x,(X['shoulder01.'+s].y-X['clavicle.'+s].y)+Math.max(0,bra[1])*.03,X['shoulder01.'+s].z-X['clavicle.'+s].z]);P.aponta('upperarm01.'+s,'lowerarm01.'+s,bra);P.aponta('lowerarm01.'+s,'wrist.'+s,ante,tm);O['wrist.'+s].quaternion.setFromEuler(new THREE.Euler(...(mao||[0,0,0])));};
  P.dedos=(lado,k)=>{for(let f=2;f<=5;f++)for(let j=1;j<=3;j++){const b=O[`finger${f}-${j}.${lado}`];const e=rest(`finger${f}-1.${lado}`,`finger${f}-2.${lado}`),ax=new THREE.Vector3(0,0,lado==='L'?-1:1).cross(e).cross(e).negate();ax.crossVectors(e,new THREE.Vector3(0,1,.0).cross(e).normalize()).normalize();const pr=new THREE.Vector3().crossVectors(e,new THREE.Vector3(lado==='L'?-1:1,-1,0).normalize()).normalize();b.quaternion.setFromAxisAngle(pr,k*(.25+.1*f*.5));}};
  P.perna=(s,a,j,ab=.105)=>{O['upperleg01.'+s].rotation.set(a,0,s==='L'?-ab:ab);O['foot.'+s].rotation.z=s==='L'?ab:-ab;O['lowerleg01.'+s].rotation.x=j;};
  P.perna('L',0,0);P.perna('R',0,0);
  P.cara=(o)=>{const w=M.morfos.map(k=>o[k]||0);malhas.forEach(m=>{if(m.morphTargetInfluences)w.forEach((v,i)=>m.morphTargetInfluences[i]=v);});};
  P.cabeca=(rx=0,ry=0,rz=0)=>{O.neck01.rotation.set(rx*.4,ry*.4,rz*.4);O.head.rotation.set(rx*.6,ry*.6,rz*.6);};
  // olhar para um ponto do mundo
  P.olhar=(x,y,z)=>{g.updateMatrixWorld(true);O.head.updateWorldMatrix(true,false);olhos.forEach(e=>{v2.set(x,y,z);O.head.worldToLocal(v2);v2.sub(e.position);const ry=Math.max(-.5,Math.min(.5,Math.atan2(v2.x,v2.z))),rx=Math.max(-.35,Math.min(.35,-Math.atan2(v2.y,Math.hypot(v2.x,v2.z))));e.rotation.set(rx,ry,0,'YXZ');});};
  return P;}
