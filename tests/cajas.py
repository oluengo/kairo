"""Recuadros y notas: dibujar arrastrando, cambiar el tamaño por las esquinas y exportar."""
import json, os, subprocess, tempfile
from comun import navegador, comprobar, fin

partes = lambda g: json.loads(g.evaluate("localStorage.getItem('esquemas-v1')"))["sheets"][0]["parts"]
punto = lambda g, x, y: g.evaluate("([x,y])=>{const p=new DOMPoint(x,y).matrixTransform(document.getElementById('cv').getScreenCTM());return[p.x,p.y]}", [x, y])


def arrastra(g, a, b):
    g.mouse.move(*punto(g, *a)); g.mouse.down()
    g.mouse.move(*punto(g, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2)); g.mouse.move(*punto(g, *b)); g.mouse.up()


medidas = lambda p: (p["x"], p["y"], p["w"], p.get("h"))

for ancho, alto in ((1300, 850), (412, 860)):
    print(f"-- {ancho}×{alto}")
    with navegador(viewport={"width": ancho, "height": alto}, accept_downloads=True) as (c, url), tempfile.TemporaryDirectory() as tmp:
        g = c.new_page(); g.goto(url); g.click("#quick [data-a=new]")
        escritorio = ancho > 900

        def cierra():
            if not escritorio and g.is_visible("#shut"):
                g.click("#shut")

        def editar():
            g.is_visible("#p-prop") or g.click("#quick [data-a=more]")

        g.click("[data-m=meta]"); g.click("#addrec")
        arrastra(g, (40, 40), (120, 100))
        r = partes(g)[-1]
        comprobar(r["t"] == "rec" and medidas(r) == (40, 40, 80, 60), f"recuadro dibujado arrastrando {medidas(r)}")
        arrastra(g, (120, 100), (150, 120))
        comprobar(medidas(partes(g)[-1]) == (40, 40, 110, 80), f"la esquina de abajo lo agranda {medidas(partes(g)[-1])}")
        arrastra(g, (40, 40), (60, 50))
        comprobar(medidas(partes(g)[-1]) == (60, 50, 90, 70), f"la de arriba deja quieta la contraria {medidas(partes(g)[-1])}")
        arrastra(g, (100, 50), (110, 60))
        comprobar(medidas(partes(g)[-1]) == (70, 60, 90, 70), f"tirando del borde se mueve {medidas(partes(g)[-1])}")
        arrastra(g, (160, 130), (75, 62))
        q = partes(g)[-1]; comprobar(q["w"] >= 10 and q["h"] >= 10, f"no se puede dar la vuelta {medidas(q)}")
        g.click("#undo"); comprobar(medidas(partes(g)[-1]) == (70, 60, 90, 70), "deshacer recupera el tamaño")
        g.mouse.click(*punto(g, 71, 100) if escritorio else punto(g, 70, 100))
        editar(); g.fill("#e-g", "Armario 1"); g.press("#e-g", "Tab"); g.fill("#e-w", "100"); g.press("#e-w", "Tab")
        comprobar(partes(g)[-1]["w"] == 100 and partes(g)[-1]["g"] == "Armario 1", "título y medidas en Editar")
        cierra()

        # el interior queda libre: se pueden colocar y tocar símbolos dentro
        if escritorio:
            g.click("[data-m=sym]")
            g.is_visible("#pal") or g.click("[data-m=sym]")
        else:
            g.click("[data-m=sym]")
        g.click("#pal button"); g.mouse.click(*punto(g, 110, 90))
        s = partes(g)[-1]
        g.mouse.click(*punto(g, 200, 40)); g.mouse.click(*punto(g, s["x"], s["y"] + 7)); g.keyboard.press("Delete")
        comprobar([p["t"] for p in partes(g)] == ["rec"], f"un símbolo dentro se coloca y se borra sin tocar el recuadro {[p['t'] for p in partes(g)]}")

        # nota
        g.click("[data-m=meta]"); g.click("#addnote")
        arrastra(g, (180, 40), (240, 80))
        comprobar(g.evaluate("document.activeElement.id") == "e-g", "la nota nueva pide el texto")
        g.fill("#e-g", "Una nota con bastante texto para ocupar unas cuantas líneas"); g.press("#e-g", "Tab"); cierra()
        n = partes(g)[-1]; comprobar(n["t"] == "nota" and medidas(n) == (180, 40, 60, 40), f"nota dibujada a su tamaño {medidas(n)}")
        arrastra(g, (240, 80), (270, 110))
        comprobar(medidas(partes(g)[-1]) == (180, 40, 90, 70), f"se agranda por la esquina {medidas(partes(g)[-1])}")
        arrastra(g, (270, 110), (205, 41))
        n = partes(g)[-1]; caja = g.evaluate("""()=>{const t=[...document.querySelectorAll('#cv text')].filter(e=>/nota|líneas/.test(e.textContent)).map(e=>e.getBoundingClientRect().bottom),
          r=[...document.querySelectorAll('#cv rect')].filter(e=>e.getAttribute('fill')=='#fff8d9')[0].getBoundingClientRect().bottom;return[Math.max(...t),r]}""")
        comprobar(n["w"] == 25 and "h" not in n and caja[0] <= caja[1] + 1, f"al encogerla, el texto nunca se sale {medidas(n)}")
        g.click("#undo"); g.mouse.click(*punto(g, 220, 90))
        g.click("#quick [data-a=rot]") if g.is_visible("#quick [data-a=rot]") else (editar(), g.click("#p-prop [data-a=rot]"), cierra())
        b = g.evaluate("()=>{const r=[...document.querySelectorAll('#cv rect')].filter(e=>e.getAttribute('fill')=='#fff8d9')[0];return['x','y','width','height'].map(k=>+r.getAttribute(k))}")
        arrastra(g, (b[0] + b[2], b[1] + b[3]), (b[0] + b[2] + 10, b[1] + b[3] - 20))
        d = g.evaluate("()=>{const r=[...document.querySelectorAll('#cv rect')].filter(e=>e.getAttribute('fill')=='#fff8d9')[0];return['x','y','width','height'].map(k=>+r.getAttribute(k))}")
        comprobar(d == [b[0], b[1], b[2] + 10, b[3] - 20], f"girada también se ajusta {b} → {d}")

        # guardar, exportar y volver a abrir
        antes = partes(g); g.reload(); comprobar(partes(g) == antes, "se conserva al recargar")
        with g.expect_download() as f:
            g.click("#pdf")
        f.value.save_as(tmp + "/a.pdf")
        comprobar("Armario 1" in subprocess.run(["pdftotext", tmp + "/a.pdf", "-"], capture_output=True, text=True).stdout, "sale en el PDF")
        if escritorio:
            for k, t in (("dxf", "RECUADROS"), ("qet", 'type="Rectangle"')):
                g.click("[data-p=exp]")
                with g.expect_download() as f:
                    g.click(f"[data-e={k}]")
                f.value.save_as(tmp + "/x"); x = open(tmp + "/x", encoding="latin-1").read()
                comprobar(t in x and "Armario 1" in x, f"sale en {k}")
        g.is_visible("#p-meta") or g.click("[data-m=meta]")
        g.click("#addrec"); g.mouse.click(*punto(g, 40, 130))
        comprobar(medidas(partes(g)[-1]) == (40, 130, 60, 40), "con un toque, tamaño de serie")
        comprobar(not c.errores, f"sin errores de página {c.errores}")
fin()
