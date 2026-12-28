"""KAI-003: idioma aparte del esquema, pegados que no se tapan y duplicar con nombre nuevo."""
import json
from comun import navegador, comprobar, fin

guardado = lambda g: json.loads(g.evaluate("localStorage.getItem('esquemas-v1')"))


def toca(g, etiqueta, n=0):
    """Pulsa un símbolo de la hoja por su etiqueta."""
    g.evaluate("""([t,n])=>{const e=[...document.querySelectorAll('#cv text')].filter(x=>x.textContent==t)[n],b=e.getBoundingClientRect(),
      r=[...document.querySelectorAll('#cv [data-id]')].map(x=>[x,x.getBoundingClientRect()]).filter(([x,q])=>x.tagName=='rect'&&q.x>b.x)
        .sort((p,q)=>Math.hypot(p[1].x-b.right,p[1].y+p[1].height/2-b.y)-Math.hypot(q[1].x-b.right,q[1].y+q[1].height/2-b.y))[0][1];
      window.__p=[r.x+r.width/2,r.y+r.height/2]}""", [etiqueta, n])
    g.mouse.click(*g.evaluate("window.__p"))


with navegador() as (c, url):
    # idioma
    g = c.new_page(); g.goto(url)
    g.click("[data-m=meta]"); g.fill("#m-cliente", "X"); g.press("#m-cliente", "Tab")
    g.select_option("#lang", "en")
    g.click("#undo")
    comprobar(g.input_value("#lang") == "en", "deshacer no cambia el idioma de la app")
    comprobar(g.input_value("#m-cliente") == "", "y deshace el último cambio del esquema")
    otro = guardado(g); otro["meta"]["lang"] = "ca"; otro["meta"]["ej"] = 0; otro["meta"]["cliente"] = "AJENO"
    g.set_input_files("#fopen", {"name": "x.json", "mimeType": "application/json", "buffer": json.dumps(otro).encode()})
    g.wait_for_function("document.getElementById('m-cliente').value=='AJENO'")
    comprobar(g.input_value("#lang") == "en", "abrir un archivo en catalán no cambia el idioma de la app")
    comprobar("Projecte / màquina" in g.inner_html("#cv"), "pero su cajetín sigue en catalán")
    g.reload()
    comprobar(g.input_value("#lang") == "en", "el idioma se recuerda al recargar")
    # quien ya usaba kairo en catalán lo sigue teniendo
    g.evaluate("localStorage.removeItem('esquemas-idioma')"); g.reload()
    comprobar(g.input_value("#lang") == "ca", "primera vez tras el cambio: conserva el idioma que tenía el esquema")
    g.close()

    # pegar
    g = c.new_page(); g.goto(url); g.evaluate("localStorage.clear()"); g.reload()
    toca(g, "S2"); g.click("#multi")
    toca(g, "S2"); g.keyboard.press("Control+c")
    for _ in range(3):
        g.keyboard.press("Control+v")
    ps = guardado(g)["sheets"][1]["parts"]; pos = [(p["x"], p["y"]) for p in ps if p["t"] == "pno"]
    comprobar(len(pos) == 4 and len(set(pos)) == 4, f"tres pegados, tres sitios distintos {pos}")
    g.select_option("#shsel", "0")
    for _ in range(2):
        g.keyboard.press("Control+v")
    pos = [(p["x"], p["y"]) for p in guardado(g)["sheets"][0]["parts"] if p["t"] == "pno"]
    comprobar(len(pos) == 2 and len(set(pos)) == 2, f"en otra hoja, tampoco se tapan {pos}")
    g.close()

    # duplicar uno
    g = c.new_page(); g.goto(url); g.evaluate("localStorage.clear()"); g.reload()

    def duplica(etiqueta, n=0):
        toca(g, etiqueta, n)
        g.click("#p-prop [data-a=dup]")
        ps = guardado(g)["sheets"][1]["parts"]
        return ps, ps[-1]

    for et in ("S2", "H1"):
        ps, q = duplica(et)
        tags = [p["g"] for p in ps if p["t"] == q["t"]]
        comprobar(len(tags) == len(set(tags)), f"duplicar {et}: etiquetas sin repetir {tags}")
    veces = g.evaluate("[...document.querySelectorAll('#cv text')].filter(x=>x.textContent=='KM1').length")
    vistos = set()
    for n in range(veces):
        ps, q = duplica("KM1", n)
        if q["t"] != "coil" and "contacto" not in vistos:
            vistos.add("contacto")
            mismos = [str(p.get("n")) for p in ps if p["g"] == "KM1" and p["t"] == q["t"]]
            comprobar(q["g"] == "KM1" and len(set(mismos)) == len(mismos), f"duplicar un contacto: mismo relé, bornes libres {mismos}")
        if q["t"] == "coil" and "coil" not in vistos:
            vistos.add("coil")
            comprobar(q["g"] != "KM1", f"duplicar la bobina: relé nuevo {q['g']}")
        g.click("#undo")
    comprobar(vistos == {"contacto", "coil"}, f"probados un contacto y la bobina {vistos}")
    comprobar(not c.errores, f"sin errores de página {c.errores}")
fin()
