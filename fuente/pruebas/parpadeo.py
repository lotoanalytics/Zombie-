"""Busca superficies encimadas (las que parpadean): triángulos de distinto color en el mismo plano que se tapan. Uso: parpadeo.py [ids]"""
import http.server,threading,functools,os,sys
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../publico');sv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=D));threading.Thread(target=sv.serve_forever,daemon=True).start()
ids=[int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else range(-1,18)
JS="""(zi)=>{const cap=[],m0=mesh;mesh=b=>{const m=m0(b);cap.push([b.v,m]);return m};let E;if(zi<0){hacerCampo();for(const k in mCache)delete mCache[k];rehacerCampo();E=camp}else E=hacerZona(zi);mesh=m0;
 const res=new Map();let tot=0;for(const[v,m]of cap){if(!E.items.some(i=>i.m===m))continue;const P=new Map(),n=v.length/39;
  for(let i=0;i<n;i++){const o=i*39,p=k=>[v[o+k*13],v[o+k*13+1],v[o+k*13+2]],a=p(0),b=p(1),c=p(2),u=b.map((q,j)=>q-a[j]),w=c.map((q,j)=>q-a[j]);let N=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]];const l=Math.hypot(...N);if(l<.004)continue;N=N.map(q=>q/l);const d=N[0]*a[0]+N[1]*a[1]+N[2]*a[2];
   const T={a,b,c,N,d,l:v[o+11],col:[v[o+6],v[o+7],v[o+8]]};for(const e of[0,1]){const k=N.map(q=>Math.round(q*60)).join()+'|'+(Math.floor(d/.02)+e);let L=P.get(k);if(!L)P.set(k,L=[]);L.push(T)}}
  const vis=new Set();for(const L of P.values()){if(L.length<2)continue;for(let i=0;i<L.length;i++)for(let j=i+1;j<L.length;j++){const A=L[i],B=L[j];if(Math.abs(A.d-B.d)>.0009)continue;if(A.l===B.l&&Math.hypot(A.col[0]-B.col[0],A.col[1]-B.col[1],A.col[2]-B.col[2])<.02)continue;const ax=Math.abs(A.N[0])>.6?0:Math.abs(A.N[1])>.6?1:2,q=[[1,2],[0,2],[0,1]][ax];
    // se tapan de verdad: recorte de triángulos
    const t=X=>{const r=[X.a,X.b,X.c].map(p=>[p[q[0]],p[q[1]]]);const s=(r[1][0]-r[0][0])*(r[2][1]-r[0][1])-(r[1][1]-r[0][1])*(r[2][0]-r[0][0]);return s<0?r.reverse():r};let S=t(A);const C=t(B);for(let e=0;e<3&&S.length;e++){const x=C[e],y=C[(e+1)%3],f=p=>(y[0]-x[0])*(p[1]-x[1])-(y[1]-x[1])*(p[0]-x[0]),O=[];for(let k=0;k<S.length;k++){const g=S[k],h=S[(k+1)%S.length],m1=f(g),m2=f(h);if(m1>=0)O.push(g);if(m1*m2<0){const z=m1/(m1-m2);O.push([g[0]+(h[0]-g[0])*z,g[1]+(h[1]-g[1])*z])}}S=O}
    let ar=0;for(let k=1;k<S.length-1;k++)ar+=((S[k][0]-S[0][0])*(S[k+1][1]-S[0][1])-(S[k][1]-S[0][1])*(S[k+1][0]-S[0][0]))/2;if(ar<.02)continue;const id=[Math.min(A.l,B.l),Math.max(A.l,B.l),A.N.map(z=>Math.round(z)).join(''),(A.a[1]).toFixed(1)].join(' ');tot+=ar;const e=res.get(id)||[0,0,[A.a.map(z=>+z.toFixed(2)),A.col.map(z=>+z.toFixed(2)),B.col.map(z=>+z.toFixed(2))]];e[0]++;e[1]+=ar;res.set(id,e)}}}
 return[zi<0?'Campamento':ZONAS[zi].n,Math.round(tot),[...res].sort((a,b)=>b[1][1]-a[1][1]).slice(0,14).map(([k,e])=>k+' x'+e[0]+' m2 '+e[1].toFixed(1)+' '+JSON.stringify(e[2]))]}"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist'])
    g=b.new_page(viewport={'width':500,'height':250});g.on('pageerror',lambda e:print('ERR',str(e)[:500],flush=True));g.route('**/*googleapis*',lambda r:r.abort());g.add_init_script("window.requestAnimationFrame=f=>{window.__f=f;return 1}")
    g.goto(f'http://127.0.0.1:{sv.server_port}/');g.wait_for_function("!!window.__f",timeout=90000,polling=200);mal=0
    for i in ids:
        r=g.evaluate("(z)=>("+JS.strip()+")(z)",i);mal+=r[1];print(r[0],'m2 encimados:',r[1],flush=True)
        for k in r[2]:print('   ',k)
    print('TOTAL',mal);b.close()
