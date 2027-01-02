"""Saca del dominó (solo lectura) los huesos de los dedos: dónde empieza y termina cada uno y sobre qué eje dobla. Deja dedos.json"""
import sys,json,time;sys.path.insert(0,'../traer-personajes')
from ver import abre
def f(g):
    g.fill('#nombre','Prueba',timeout=3000);g.evaluate("document.getElementById('listo').click()");time.sleep(1);S={}
    for s in 'hm':
        S[s]=g.evaluate("""async s=>{Object.assign(Domino.AV,{sexo:s});await Domino.aplicar();const p=Domino.yo,o={};for(const L of 'LR'){const B=p.brazo[L];o[L]={palma:B.palma.toArray(),d:B.dedos.map(d=>{const n=`finger${d.i}-${d.k}.${L}`;return{i:d.i,k:d.k,h:p.h[n].toArray(),t:p.t[n].toArray(),e:d.e.toArray(),fi:d.fi}})}}return o}""",s)
    json.dump(S,open('dedos.json','w'));print({s:{L:len(S[s][L]['d']) for L in 'LR'} for s in S})
abre(f)
