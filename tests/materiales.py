"""Lista de materiales: cuenta aparatos (no contactos), suma por referencia y sale en el PDF y en CSV."""
import csv, io, json, os, subprocess, tempfile
from comun import navegador, comprobar, fin

with navegador(accept_downloads=True) as (c, url), tempfile.TemporaryDirectory() as tmp:
    g = c.new_page(); g.goto(url)

    def baja(accion, nombre):
        with g.expect_download() as d:
            accion()
        f = os.path.join(tmp, nombre); d.value.save_as(f)
        return f, d.value.suggested_filename

    def lista():
        g.click("[data-p=exp]")
        f, n = baja(lambda: g.click("[data-e=mat]"), "m.csv")
        b = open(f, "rb").read()
        comprobar(b[:3] == b"\xef\xbb\xbf" and n.endswith(".csv"), f"CSV que Excel abre con tildes: {n}")
        return list(csv.DictReader(io.StringIO(b.decode("utf-8-sig")), delimiter=";"))

    m = {r["Etiqueta"]: r for r in lista()}
    print("     ", *[" | ".join(r.values()) for r in m.values()], sep="\n      ")
    comprobar(m["KM1"]["Cantidad"] == "1" and m["KM1"]["Tipo"] == "Contactor", "KM1 sale una vez, aunque tenga polos, bobina y contactos")
    n = json.loads(g.evaluate("(localStorage.getItem('esquemas-v1'))") or "null")
    comprobar(m["FR1"]["Cantidad"] == "1", "el térmico, una vez")
    comprobar(int(m["X1"]["Cantidad"]) > 5, "las bornas se cuentan por regletero")
    comprobar("Verde" in m["H1"]["Tipo"], "el piloto dice su color")

    # la referencia se escribe en Editar y vale para todo el aparato
    def referencia(etiqueta, ref):
        g.evaluate("""t=>{const e=[...document.querySelectorAll('#cv text')].find(x=>x.textContent==t).getBoundingClientRect(),
          r=[...document.querySelectorAll('#cv rect[data-id]')].map(x=>x.getBoundingClientRect()).filter(q=>q.x+q.width>e.right)
            .sort((p,q)=>Math.hypot(p.x-e.right,p.y+p.height/2-e.y)-Math.hypot(q.x-e.right,q.y+q.height/2-e.y))[0];window.__p=[r.x+r.width/2,r.y+r.height/2]}""", etiqueta)
        g.mouse.click(*g.evaluate("window.__p"))
        g.fill("#e-f", ref); g.press("#e-f", "Tab")

    for et in ("H1", "H2"):
        referencia(et, "XB4-BVM")
    referencia("S2", "=1+1;\"x\"")
    m = {r["Etiqueta"]: r for r in lista()}
    comprobar("H1" in m and "H2" in m, "dos pilotos de distinto color no se suman aunque compartan referencia")
    comprobar(m["S2"]["Referencia"] == "'=1+1;\"x\"", "una referencia que parece fórmula no se ejecuta en Excel")
    referencia("H2", "ZB5"); referencia("S1", "REF-S"); referencia("S2", "REF-S")
    g.click("#p-prop [data-a=dup]")
    m = {r["Etiqueta"]: r for r in lista()}
    comprobar(m.get("S2, S3", {}).get("Cantidad") == "2", "dos pulsadores iguales con la misma referencia: 2 unidades")

    f, _ = baja(lambda: g.click("#pdf"), "a.pdf")
    txt = subprocess.run(["pdftotext", "-layout", f, "-"], capture_output=True, text=True).stdout.split("\f")
    comprobar(len(txt) == 5 and "Lista de materiales" in txt[3] and "XB4-BVM" in txt[3] and "4 de 4" in txt[3], "última página del PDF")
    g.click("[data-p=hoja]"); g.select_option("#mats", "0"); g.keyboard.press("Escape")
    f, _ = baja(lambda: g.click("#pdf"), "b.pdf")
    txt = subprocess.run(["pdftotext", "-layout", f, "-"], capture_output=True, text=True).stdout
    comprobar("Lista de materiales" not in txt and "3 de 3" in txt, "«No incluir» la quita del PDF")

    # un esquema guardado antes de existir la lista no cambia su PDF
    g.evaluate("()=>{const o=JSON.parse(localStorage.getItem('esquemas-v1'));delete o.meta.mat;localStorage.setItem('esquemas-v1',JSON.stringify(o))}")
    g.reload()
    comprobar(g.input_value("#mats") == "0" and "Materiales" not in g.inner_text("#shsel"), "los esquemas de antes siguen con las mismas hojas")

    # muchos aparatos: varias páginas y sin textos cortados
    o = json.loads(g.evaluate("localStorage.getItem('esquemas-v1')")); o["meta"].update(mat="1", bornas="0")
    base = {"t": "pno", "x": 50, "y": 50, "r": 0, "d": "Descripción bastante larga que no cabe en una sola línea de la tabla"}
    o["sheets"] = [{"n": "A", "wires": [], "parts": [{**base, "id": f"e{i}", "g": f"S{i}", "f": "MISMA" if i > 20 else ""} for i in range(1, 81)]}]
    g.set_input_files("#fopen", {"name": "x.json", "mimeType": "application/json", "buffer": json.dumps(o).encode()})
    g.wait_for_selector("#docs:not([hidden])")
    f, _ = baja(lambda: g.click("#pdf"), "c.pdf")
    txt = subprocess.run(["pdftotext", "-layout", f, "-"], capture_output=True, text=True).stdout
    comprobar(all(f"S{i}" in txt for i in range(1, 81)) and txt.count("\f") > 3, f"80 pulsadores en {txt.count(chr(12))} páginas, no falta ninguno")
    g.select_option("#shsel", "b0"); g.screenshot(path=os.environ.get("CAPTURA", os.path.join(tmp, "x.png")))
    comprobar(not c.errores, f"sin errores de página {c.errores}")
fin()
