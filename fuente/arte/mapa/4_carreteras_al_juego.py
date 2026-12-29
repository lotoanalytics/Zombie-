# Pasa al juego las carreteras, el río, la costa y las ruinas del mapa (sale de 2_santo_domingo.py → /tmp/mundo.json).
import json,math,pathlib
d=json.load(open('/tmp/mundo.json'));P=d['P']
o=[]
for r,v in zip(d['RU'],d['V']):
    if r[0]=='ent':continue
    # un punto cada ~26 m basta: el juego los une con una curva suave
    a=[v[0]];l=0
    for p,q in zip(v,v[1:]):
        l+=math.dist(p,q)
        if l>=26:a.append(q);l=0
    if math.dist(a[-1],v[-1])<14 and len(a)>2:a.pop()
    a.append(v[-1]);o.append([*r,[round(c) for p in a for c in p]])
SD=[''.join(chr(60+max(-20,min(31,c))) for c in f[::2]) for f in d['SD'][::2]]
t="/* datos del mapa: los escribe fuente/arte/mapa/4_carreteras_al_juego.py. Metros desde la esquina noroeste de Santo Domingo */\n"
t+="const SDR="+json.dumps(o,separators=(',',':'))+";\n"
t+="const SDRIO="+json.dumps([[round(a),round(b)] for a,b in d['rio']],separators=(',',':'))+";\n"
t+="const SDRU="+json.dumps(d['ru'],separators=(',',':'))+";\n"
t+=f"/* distancia a la costa cada 20 m, de 2 en 2 metros: letra - 60. Negativo es mar */const SDW1={len(SD[0])},SDC="+json.dumps(''.join(SD))+";\n"
pathlib.Path(__file__).resolve().parents[2].joinpath('juego/3h-datos.js').write_text(t);print(len(t),len(SD),len(SD[0]))
