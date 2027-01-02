"""python3 encimadas.py [ids]  -> caras encimadas (las que parpadean) por lugar, entre todas las mallas; cerca y lejos"""
import pathlib,http.server,threading,functools,sys,json,time
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(pathlib.Path(__file__).resolve().parents[2]/'publico')));threading.Thread(target=sv.serve_forever,daemon=True).start()
ids=[int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 and sys.argv[1] else range(-1,18)
COP=r"""// cuenta caras encimadas en la escena actual: usa las mallas guardadas por window.__MB
window.copla=(TOL=.006)=>{const F=[];let nt=0;
 for(const[gi,g]of window.__MB.entries()){for(const key of['v','al']){const v=g.b[key];for(let i=0;i<v.length;i+=39){nt++;const ax=v[i],ay=v[i+1],az=v[i+2],ux=v[i+13]-ax,uy=v[i+14]-ay,uz=v[i+15]-az,wx=v[i+26]-ax,wy=v[i+27]-ay,wz=v[i+28]-az;let nx=uy*wz-uz*wy,ny=uz*wx-ux*wz,nz=ux*wy-uy*wx;const A=Math.hypot(nx,ny,nz);if(A<.02)continue;nx/=A;ny/=A;nz/=A;F.push([nx,ny,nz,nx*ax+ny*ay+nz*az,g,i,key,A/2,g.b.leve||0])}}}
 const M=new Map(),q=x=>Math.round(x*50);for(const f of F){const k=q(f[0])+','+q(f[1])+','+q(f[2]);let a=M.get(k);if(!a)M.set(k,a=[]);a.push(f)}
 const out=[];let par=0,ar=0;
 for(const a of M.values()){if(a.length<2)continue;a.sort((x,y)=>x[3]-y[3]);const n=a[0],ab=Math.abs(n[1])>.7?[[1,0,0],[0,0,1]]:Math.abs(n[0])>.7?[[0,0,1],[0,1,0]]:[[1,0,0],[0,1,0]];
  const P=(f,o)=>{const v=f[4].b[f[6]],i=f[5]+o*13;return[v[i]*ab[0][0]+v[i+1]*ab[0][1]+v[i+2]*ab[0][2],v[i]*ab[1][0]+v[i+1]*ab[1][1]+v[i+2]*ab[1][2]]};
  for(const f of a){f.p=[P(f,0),P(f,1),P(f,2)];f.b=[Math.min(...f.p.map(p=>p[0])),Math.max(...f.p.map(p=>p[0])),Math.min(...f.p.map(p=>p[1])),Math.max(...f.p.map(p=>p[1]))]}
  for(let i=0;i<a.length;i++)for(let j=i+1;j<a.length&&a[j][3]-a[i][3]<TOL;j++){const f=a[i],g=a[j];const x0=Math.max(f.b[0],g.b[0]),x1=Math.min(f.b[1],g.b[1]),y0=Math.max(f.b[2],g.b[2]),y1=Math.min(f.b[3],g.b[3]);if(x1-x0<.04||y1-y0<.04)continue;
   // recorte de un triangulo contra otro
   let pol=f.p.slice();const t=g.p,s=Math.sign((t[1][0]-t[0][0])*(t[2][1]-t[0][1])-(t[1][1]-t[0][1])*(t[2][0]-t[0][0]))||1;for(let e=0;e<3&&pol.length;e++){const A=t[e],B=t[(e+1)%3],d=p=>s*((B[0]-A[0])*(p[1]-A[1])-(B[1]-A[1])*(p[0]-A[0]));const o=[];for(let k=0;k<pol.length;k++){const p=pol[k],r=pol[(k+1)%pol.length],dp=d(p),dr=d(r);if(dp>=0)o.push(p);if(dp>=0!==dr>=0){const u=dp/(dp-dr);o.push([p[0]+(r[0]-p[0])*u,p[1]+(r[1]-p[1])*u])}}pol=o}
   let ae=0;for(let k=1;k+1<pol.length;k++)ae+=((pol[k][0]-pol[0][0])*(pol[k+1][1]-pol[0][1])-(pol[k][1]-pol[0][1])*(pol[k+1][0]-pol[0][0]))/2;ae=Math.abs(ae);if(ae<.01)continue;
   const vf=f[4].b[f[6]],vg=g[4].b[g[6]],I=f[5],J=g[5],dc=Math.abs(vf[I+6]-vg[J+6])+Math.abs(vf[I+7]-vg[J+7])+Math.abs(vf[I+8]-vg[J+8]);if(vf[I+11]===vg[J+11]&&dc<.03)continue;
   par++;ar+=ae;out.push([ae,g[3]-f[3],vf[I],vf[I+1],vf[I+2],vf[I+11],vg[J+11],f[4].cap,g[4].cap,(f[4].b.qs||[])[f[6]==='v'?I/39:-1]||f[6],(g[4].b.qs||[])[g[6]==='v'?J/39:-1]||g[6]])}}
 return{nt,par,ar,out}};
"""
JS="""(zi)=>{const cap=[],m0=mesh;mesh=(b,h)=>{const m=m0(b,h);if(b.v)cap.push({b,m});return m};const t0=performance.now();window.TSEP=0;if(!window.__s0){window.__s0=separa;const f=separa;separa=(...a)=>{const t=performance.now(),r=f(...a);window.TSEP+=performance.now()-t;return r}}let E;if(zi<0){hacerCampo();for(const k in mCache)delete mCache[k];rehacerCampo();E=camp}else E=hacerZona(zi);const t1=performance.now()-t0;mesh=m0;
 const near=[],far=[];for(const c of cap){const o=E.items.find(i=>i.m===c.m);if(!o||o.x||o.z&&!o.fijo){continue}if(!o.d0)near.push(c);if(!o.d1||o.d0)far.push(c)}
 const R=[];for(const[n,l,t]of[['cerca',near,.0035],['lejos',far,.008]]){window.__MB=l;const r=copla(t);const g=new Map();for(const o of r.out){const k=[o[5]&63,o[6]&63].join('/');const q=g.get(k)||[0,0,[]];q[0]++;q[1]+=o[0];if(q[2].length<1)q[2]=[o[1],o[2],o[3],o[4]].map(x=>+x.toFixed(4));g.set(k,q)}R.push([n,r.nt,r.par,+r.ar.toFixed(1),[...g].sort((a,b)=>b[1][1]-a[1][1]).slice(0,6).map(([k,q])=>k+' x'+q[0]+' '+q[1].toFixed(1)+'m2 '+q[2])])}
 return[zi<0?'Campamento':ZONAS[zi].n,Math.round(t1),Math.round(window.TSEP||0),R]}"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    g=b.new_page(viewport={'width':400,'height':200});g.on('pageerror',lambda e:print('ERR',str(e)[:500],flush=True));g.route('**/*googleapis*',lambda r:r.abort());g.add_init_script("window.requestAnimationFrame=f=>{window.__f=f;return 1}")
    g.goto(f'http://127.0.0.1:{sv.server_port}/');g.wait_for_function("!!window.__f",timeout=90000,polling=200);g.evaluate('()=>{'+COP+'}');T=[0,0]
    for i in ids:
        r=g.evaluate("(z)=>("+JS+")(z)",i);print(r[0],'armar',r[1],'ms, separar',r[2],'ms')
        for q in r[3]:
            print('  ',q[0],'triángulos',q[1],'encimadas',q[2],'m2',q[3]);T[0]+=q[2];T[1]+=q[3]
            for k in q[4][:4 if len(sys.argv)>2 else 2]:print('      ',k)
        sys.stdout.flush()
    print('TOTAL',T);b.close()
