"""Cualquier cable se puede seleccionar tocándolo y borrar, en móvil y escritorio, también con «Cable» activo."""
import json
from comun import navegador, comprobar, fin

hoja = lambda g: json.loads(g.evaluate("localStorage.getItem('esquemas-v1')"))["sheets"][1]
punto = lambda g, x, y: g.evaluate("([x,y])=>{const p=new DOMPoint(x,y).matrixTransform(document.getElementById('cv').getScreenCTM());return[p.x,p.y]}", [x, y])

for ancho, alto, tactil in ((1300, 850, False), (412, 860, True)):
    print(f"-- {ancho}×{alto}")
    with navegador(viewport={"width": ancho, "height": alto}, has_touch=tactil) as (c, url):
        g = c.new_page(); g.goto(url)
        toca = lambda x, y: (g.touchscreen.tap if tactil else g.mouse.click)(*punto(g, x, y))
        g.evaluate("window.__sel=()=>document.querySelector('#cv path[stroke-opacity=\".3\"]')?.getAttribute('d')||''")
        for k in ("directo", "estrella", "bombas"):
            if tactil:
                g.is_visible("#tpl") or g.click("[data-m=file]")
            else:
                g.click("[data-p=tpl]")
            g.click(f"[data-k={k}]")
            malos = []
            g.select_option("#shsel", "1")
            for w in hoja(g)["wires"]:
                a, b = max(zip(w["p"], w["p"][1:]), key=lambda s: abs(s[0][0] - s[1][0]) + abs(s[0][1] - s[1][1]))
                d = "M" + "L".join(f"{p[0]} {p[1]}" for p in w["p"]); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
                for _ in range(3):
                    toca(*m)
                    if g.evaluate("__sel()") == d:
                        break
                else:
                    malos.append(d)
                g.keyboard.press("Escape"); toca(280, 165)
            comprobar(not malos, f"{k}: los {len(hoja(g)['wires'])} cables se seleccionan en el centro, en 3 toques como mucho {malos}")

        n = len(hoja(g)["wires"]); w = max(hoja(g)["wires"], key=lambda w: abs(w["p"][0][0] - w["p"][1][0]))
        m = ((w["p"][0][0] + w["p"][1][0]) / 2, w["p"][0][1])
        toca(m[0], m[1] + (4 if tactil else 1))
        g.click("#quick [data-a=del]" if tactil else "#p-prop [data-a=del]")
        comprobar(len(hoja(g)["wires"]) == n - 1, "tocando cerca se selecciona, y «Borrar» lo quita")
        g.click("#undo"); g.click("[data-m=wire]"); toca(*m)
        comprobar(g.is_visible("#delw") and "Borrar este cable" in g.inner_text("#hint"), "con «Cable» activo, al tocar un cable se ofrece borrarlo")
        q = g.evaluate("()=>{const a=document.querySelector('#delw').getBoundingClientRect(),b=document.querySelector('#done').getBoundingClientRect();return[a.left,b.right]}")
        comprobar(q[0] >= 0 and q[1] <= ancho, f"los botones caben {q}")
        q = g.evaluate("()=>{const r=document.createRange();r.selectNodeContents(document.querySelector('#msg'));const a=r.getBoundingClientRect(),b=document.querySelector('#delw').getBoundingClientRect();return a.right<=b.left||a.bottom<=b.top}")
        comprobar(q, "el texto no pisa el botón")
        g.click("#delw")
        comprobar(len(hoja(g)["wires"]) == n - 1 and w["id"] not in [x["id"] for x in hoja(g)["wires"]], "y borra ese")
        g.click("#undo"); toca(*m); g.click("#done")
        comprobar(len(hoja(g)["wires"]) == n and not g.is_visible("#delw"), "cancelar no borra nada")

        # recuadro: el título está a mano
        g.click("[data-m=meta]"); g.click("#addrec"); toca(200, 30)
        if tactil:
            g.click("#quick [data-a=tit]")
        comprobar(g.is_visible("#e-g"), "el campo del título queda a la vista")
        g.fill("#e-g", "Cuadro 1"); g.press("#e-g", "Tab")
        comprobar(hoja(g)["parts"][-1]["g"] == "Cuadro 1", "título del recuadro")
        comprobar(not c.errores, f"sin errores de página {c.errores}")
fin()
