from ver import *
def f(g):
    try:
        g.fill('#nombre','Prueba',timeout=3000);g.evaluate("document.getElementById('listo').click()")
    except Exception as e:print('sin nombre',str(e)[:100])
    time.sleep(1)
    print(g.evaluate("JSON.stringify([Domino.AV,Domino.Ropa])")[:2500])
    for s in 'hm':
        r=g.evaluate("""async s=>{Object.assign(Domino.AV,{sexo:s,camisa:11,jean:5,gorro:0,lentes:0});await Domino.aplicar();const p=Domino.yo,o=[];for(const n in p.m){const m=p.m[n],M=m.material,g=m.geometry,a=g.attributes;const i=M.map&&M.map.image;o.push([n,m.visible,M.visible,a.position.count,g.index?g.index.count:0,M.name,M.color.getHexString(),i?i.width+'x'+i.height+' '+(i.src||i.constructor.name).slice(-40):0,M.alphaTest,M.transparent,Object.keys(a).join(),m.scale.x,m.userData.todo?m.userData.todo.length:0,m.parent.type])}return{o,b:Object.keys(p.b).join(' '),av:Domino.AV,hij:p.g.children.map(c=>c.type+':'+c.name+':'+c.visible).join(' ')}}""",s)
        for x in r['o']:print(x)
        print(r['b'],r['av'],r['hij'])
        g.evaluate("Domino.foco('cuerpo',.3);for(let i=0;i<60;i++)Domino.paso(.04);Domino.dibuja()");g.screenshot(path=f'/tmp/d_{s}.png')
abre(f)
