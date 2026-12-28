import sys;sys.path.insert(0,'/home/claude/traer')
from ver import *
import base64
JS=r"""async ([s,pelo,todo])=>{
 Object.assign(Domino.AV,{sexo:s,camisa:11,jean:5,zapato:0,gorro:0,lentes:0,barba:0,cuerpo:0,tono:3,tinte:0,rostro:s==='m'?1:0,pelo});await Domino.aplicar();const p=Domino.yo,b64=a=>{const u=new Uint8Array(a.buffer,a.byteOffset,a.byteLength);let r='';for(let i=0;i<u.length;i+=32768)r+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return btoa(r)};
 for(const n in p.b)p.b[n].quaternion.identity();const V=THREE.Vector3,Q=THREE.Quaternion,inv={};
 for(const n in p.b){p.b[n].scale.set(1,1,1)}
 // reposo: cada hueso en su sitio
 const nombres=Object.keys(p.b);for(const n of nombres){const o=p.b[n],pa=o.parent;o.position.copy(p.h[n]);if(pa.isBone){const k=nombres.find(q=>p.b[q]===pa);o.position.sub(p.h[k])}}
 const R0=p.g.rotation.clone(),P0=p.g.position.clone();p.g.rotation.set(0,0,0);p.g.position.set(0,0,0);p.g.updateMatrixWorld(true);
 // puño medio cerrado
 const cur=[.45,.95,1.05,1.1,1.15];for(const L of 'LR')for(const o of p.brazo[L].dedos){const c=cur[o.i-1]*(o.i===1?[.6,.8,.8]:[1,1.15,.8])[o.k-1];o.b.quaternion.setFromAxisAngle(o.e,c);if(o.k===1&&o.i>1)o.b.quaternion.premultiply(new Q().setFromAxisAngle(p.brazo[L].palma,o.fi*Math.min(1,cur[o.i-1]/1.1)))}
 p.g.updateMatrixWorld(true);const SM=p.esq.bones.map((b,i)=>new THREE.Matrix4().multiplyMatrices(b.matrixWorld,p.esq.boneInverses[i]));
 const lista=[];p.g.traverse(o=>{if(o.isSkinnedMesh&&o.visible&&o.material.visible)lista.push(o)});const sal=[];
 const foto=(im)=>{const c=document.createElement('canvas');c.width=im.width;c.height=im.height;c.getContext('2d').drawImage(im,0,0);return c.toDataURL('image/png')};
 for(const o of lista){const n=Object.keys(p.m).find(k=>p.m[k]===o)||'extra';if(!todo&&!(n.startsWith('pelo')||n==='extra'))continue;const g=o.geometry,a=g.attributes,P=Float32Array.from(a.position.array),N=Float32Array.from({length:a.normal.count*3},(_,i)=>a.normal.array[i]),nv=a.position.count;
  const mo=g.morphAttributes.position,inf=o.morphTargetInfluences;let ges=[];if(mo)mo.forEach((q,i)=>{const nm=q.name;const w=nm==='blink'&&p.rostros?.13*p.rostros.d.parpadeo[p.rostro||0]:0;ges.push([nm,w]);if(w)for(let j=0;j<P.length;j++)P[j]+=q.array[j]*w});
  const v=new V,t=new V,si=a.skinIndex.array,sw=a.skinWeight.array,D=/wrist|finger/;
  for(let i=0;i<nv;i++){let to=0,fi=0;for(let e=0;e<4;e++){to+=sw[i*4+e];if(sw[i*4+e]&&nombres[si[i*4+e]].startsWith('finger'))fi=1}if(!fi)continue;v.set(0,0,0);const nn=new V;for(let e=0;e<4;e++){const w=sw[i*4+e]/to;if(!w)continue;t.fromArray(P,i*3).applyMatrix4(SM[si[i*4+e]]);v.addScaledVector(t,w);t.fromArray(N,i*3).transformDirection(SM[si[i*4+e]]);nn.addScaledVector(t,w)}v.toArray(P,i*3);nn.normalize().toArray(N,i*3)}
  const M=o.material,m=M.map,ti=[];sal.push({capa:a.capa?b64(Float32Array.from(a.capa.array)):null,borde:a.borde?b64(Float32Array.from(a.borde.array)):null,n,mk:M.type,nv,P:b64(P),N:b64(Float32Array.from(N)),U:b64(Float32Array.from({length:nv*2},(_,i)=>a.uv.normalized?a.uv.array[i]/65535:a.uv.array[i])),I:b64(Uint8Array.from(si)),W:b64(Uint8Array.from(sw)),T:b64(Uint32Array.from(g.index.array)),col:M.color.toArray(),em:M.emissive.toArray(),emap:!!M.emissiveMap,at:M.alphaTest,tr:M.transparent,side:M.side,rep:m?[m.repeat.x,m.repeat.y,m.offset.x,m.offset.y,m.flipY?1:0]:null,ges,tex:m?foto(m.image):null})}
 const br={};for(const L of 'LR'){const B=p.brazo[L];br[L]={u0:B.u0.toArray(),f0:B.f0.toArray(),n0:B.n0.toArray(),med:B.med.toArray(),palma:B.palma.toArray()}}
 const h={};for(const n of nombres)h[n]=p.h[n].toArray();return{nombres,h,br,sal,pads:nombres.map(n=>{const pa=p.b[n].parent;return pa.isBone?nombres.findIndex(k=>p.b[k]===pa):-1})}}"""
TONO=r"""async ([s,t,pelo])=>{Object.assign(Domino.AV,{sexo:s,tono:t,pelo});await Domino.aplicar();const o={};for(const n of['head','cuerpo']){o[n]=Domino.yo.m[n].material.map.image.toDataURL('image/png')}return o}"""
EXTRA=r"""async ([s,c])=>{Object.assign(Domino.AV,{sexo:s,camisa:c});await Domino.aplicar();const i=Domino.yo.m.camisa.material.map.image;return i.toDataURL('image/png')}"""
PELO={'h':['short02','short04','culturalibre_hair_02'],'m':['bob02','elvs_double_mh_braid','culturalibre_hair_01','rehmanpolanski_hair_bun_brown']}
import pickle
def f(g):
    g.fill('#nombre','Prueba',timeout=3000);g.evaluate("document.getElementById('listo').click()");time.sleep(1);S={}
    J2=JS.replace("const lista=[]","{const o=p.m.cuerpo,u=o.userData;o.geometry.attributes.position.array.set(u.base);o.geometry.setIndex(new THREE.BufferAttribute(Uint32Array.from(u.todo),1))}const lista=[]").replace("sal.push({","sal.push({bra:a.bra?b64(Float32Array.from({length:nv},(_,i)=>a.bra.getX(i))):null,")
    assert J2!=JS
    for s in 'hm':
        d=g.evaluate(J2,[s,PELO[s][0],True]);d['sal']=[{k:v for k,v in x.items() if k!='tex'} for x in d['sal'] if x['n'] in('cuerpo','head')];S[s]=d;print(s,[(x['n'],x['nv'],len(x['T'])) for x in d['sal']])
    pickle.dump(S,open('/home/claude/trajes/cuerpo.pkl','wb'))
abre(f)
