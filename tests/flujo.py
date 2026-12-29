"""Recorrido básico: abrir el ejemplo, dibujar, deshacer y exportar PDF, DXF y QElectroTech."""
import base64, io, json, os, re, tempfile, xml.dom.minidom, zipfile
from comun import RAIZ, navegador, comprobar, fin

PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAoAAAAKCAIAAAACUFjqAAAAEklEQVR4nGP4z8CAB+GTG8HSALfKY52fTcuYAAAAAElFTkSuQmCC")
piezas = lambda g: json.loads(g.evaluate("localStorage.getItem('esquemas-v1')"))["sheets"][1]

with navegador(accept_downloads=True) as (c, url), tempfile.TemporaryDirectory() as tmp:
    g = c.new_page(); g.goto(url)
    comprobar(g.title() == "kairo · Editor de esquemas eléctricos", f"título: {g.title()}")
    comprobar(g.locator("#cv text").count() > 50, "abre el ejemplo")
    g.select_option("#lang", "en")
    comprobar("Revision no." in g.text_content("#mf") and "Review" in g.text_content("#menus"), "en inglés, la revisión del plano no se confunde con el menú")
    g.select_option("#lang", "es")
    comprobar(g.evaluate("document.fonts.load('16px Inter').then(f=>f.length)") == 1, "la letra Inter sale del repo")

    # dibujar: dos símbolos y un cable entre ellos
    punto = lambda x, y: g.evaluate("([x,y])=>{const p=new DOMPoint(x,y).matrixTransform(document.getElementById('cv').getScreenCTM());return[p.x,p.y]}", [x, y])
    for x in (100, 130):
        t = g.evaluate("document.querySelector('#pal [data-t]').dataset.t")
        g.is_visible("#pal") or g.click("[data-m=sym]")
        g.click(f"#pal [data-t={t}]")
        g.mouse.click(*punto(x, 120))
    s = piezas(g); a, b = s["parts"][-2:]
    comprobar(a["t"] == b["t"] == t and a["x"] != b["x"], "coloca dos símbolos")
    n = len(s["wires"])
    g.click("[data-m=wire]")
    g.mouse.click(*punto(a["x"], a["y"])); g.mouse.click(*punto(b["x"], b["y"]))
    comprobar(len(piezas(g)["wires"]) == n + 1, "traza un cable")
    g.click("#undo"); comprobar(len(piezas(g)["wires"]) == n, "deshacer quita el cable")
    g.click("#undo"); comprobar(len(piezas(g)["parts"]) == len(s["parts"]) - 1, "y luego el símbolo")
    g.click("#redo"); comprobar(len(piezas(g)["parts"]) == len(s["parts"]), "rehacer lo devuelve")

    g.click("[data-m=meta]")
    g.set_input_files("#logo", {"name": "l.png", "mimeType": "image/png", "buffer": PNG})
    g.wait_for_selector("#cv image")

    def baja(accion):
        with g.expect_download() as d:
            accion()
        f = os.path.join(tmp, d.value.suggested_filename); d.value.save_as(f)
        return open(f, "rb").read()

    def exporta(k):
        g.click("[data-p=exp]")
        return baja(lambda: g.click(f"[data-e={k}]"))

    pdf = baja(lambda: g.click("#pdf"))
    comprobar(pdf[:5] == b"%PDF-" and b"/Subtype /Image" in pdf, "PDF, con el logo")
    dxf = exporta("dxf").decode("latin-1")
    comprobar(dxf.strip().endswith("EOF") and "KM1" in dxf, "DXF")
    comprobar(len(zipfile.ZipFile(io.BytesIO(exporta("dxfs"))).namelist()) >= 2, "DXF de todas las hojas")
    qet = exporta("qet"); x = xml.dom.minidom.parseString(qet)
    comprobar(len(x.getElementsByTagName("diagram")) == 2 and len(x.getElementsByTagName("conductor")) > 20, "QElectroTech")
    comprobar(b"<svg" in exporta("svg") and exporta("png")[:4] == b"\x89PNG", "SVG y PNG")
    g.set_input_files("#fopen", {"name": "x.qet", "mimeType": "text/xml", "buffer": qet})
    g.wait_for_selector("#docs:not([hidden])")
    comprobar(g.locator("#docs > span").count() == 2, "y el .qet se vuelve a abrir")
    comprobar(not c.errores, f"sin errores, bloqueos de la CSP ni peticiones a otros servidores {c.errores}")

for w, h in ((412, 860), (360, 640), (860, 412)):
    with navegador(viewport={"width": w, "height": h}) as (c, url):
        g = c.new_page(); g.goto(url)
        q = g.evaluate("()=>{const m=document.getElementById('cv').getScreenCTM(),p=(x,y)=>new DOMPoint(x,y).matrixTransform(m);return[p(10,10).x,p(287,200).x]}")
        comprobar(q[0] >= 0 and q[1] <= w + .5, f"móvil {w}×{h}: la hoja cabe a lo ancho {[round(v) for v in q]}")

js = open(os.path.join(RAIZ, "kairo.js"), encoding="utf8").read()
for n in ("CA", "EN"):
    trozos = re.findall(rf"(?:const {n}=|Object\.assign\({n},)(\{{.*?\}})\s*(?:\)|;|,\n|$)", js, re.S | re.M)
    claves = [k[1] for t in trozos for k in re.findall(r"""(?<=[{,])\s*(["'])((?:(?!\1).)+)\1\s*:\s*["']""", t)]
    rep = sorted({k for k in claves if claves.count(k) > 1})
    comprobar(len(claves) > 150 and not rep, f"traducciones {n}: {len(claves)}, sin claves repetidas {rep}")
fin()
