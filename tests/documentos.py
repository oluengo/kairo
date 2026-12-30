"""Documentación técnica: editor con formato a la vista, imágenes, enlaces uno a uno, anexos y PDF."""
import json, re, subprocess, tempfile
from comun import navegador, comprobar, fin

FIN = "()=>{const e=document.querySelector('#txt');e.focus();getSelection().selectAllChildren(e.lastElementChild);getSelection().collapseToEnd()}"
lee = lambda g, n: json.loads(g.evaluate("k=>localStorage.getItem(k)", "esquemas-v1" + (f"-{n}" if n else "")) or "null")

MD = r"""# Título
Párrafo normal con **algo en negrita** y 5 \* 3 \| fin.

## Sub
- uno
- dos **fuerte**
1. primero
2. segundo
- [ ] pendiente
- [x] hecho
> Aviso **importante**
> segunda línea
| A | B |
|---|---|
| a1 \| x | **b1** |
|  | b2 |
===
1\. no es una lista
\# no es un título
\- ni esto
---
Final"""

with navegador(accept_downloads=True, viewport={"width": 1400, "height": 900}) as (c, url), tempfile.TemporaryDirectory() as tmp:
    g = c.new_page(); g.goto(url)

    def pro(b):
        g.click("[data-p=pro]"); g.click(b)

    def espera():
        g.wait_for_timeout(750)

    def baja(accion, nombre):
        with g.expect_download() as d:
            accion()
        d.value.save_as(tmp + "/" + nombre)
        return tmp + "/" + nombre

    # crear enlazado
    pro("#docde"); espera()
    e, d = lee(g, 0), lee(g, 2)
    comprobar(d["meta"]["tipo"] == "doc" and d["meta"]["ref"] == "E-001" and e["meta"]["ref"] == d["meta"]["plano"] == "D-001", "crear desde el esquema enlaza los dos")
    comprobar("#" not in g.inner_text("#txt") and "**" not in g.inner_text("#txt") and g.locator("#txt h1").count() >= 4, "el editor no enseña marcas")

    # texto → editor → texto sin cambios
    d["txt"] = MD
    g.evaluate("v=>localStorage.setItem('esquemas-v1-2',v)", json.dumps(d)); g.reload()
    g.evaluate(FIN); g.keyboard.type("."); espera()
    comprobar(lee(g, 2)["txt"] == MD + ".", "abrir y editar no altera el resto del texto")
    if lee(g, 2)["txt"] != MD + ".":
        print("     ", lee(g, 2)["txt"].split("\n"))
    comprobar("no es una lista" in g.inner_text("#txt p >> nth=-3") or g.locator("#txt ol").count() == 1, "lo escapado se queda como texto")

    # escribir de cero, como lo haría una persona
    pro("#docnew"); espera()
    comprobar(not lee(g, 3)["meta"].get("ref"), "un documento nuevo no está enlazado")
    comprobar("Esquema" not in g.locator("#hojas svg").first.text_content(), "y su pie no lleva la casilla de esquema")
    g.click("#txt"); g.keyboard.press("Control+a"); g.keyboard.press("Delete")
    B = lambda k: g.click(f"[data-f={k}]")
    B("h1"); g.keyboard.type("Bomba"); g.keyboard.press("Enter"); g.keyboard.type("Texto # con * raro y "); B("b"); g.keyboard.type("fuerte"); B("b"); g.keyboard.type(" fin"); g.keyboard.press("Enter")
    B("ul"); g.keyboard.type("uno"); g.keyboard.press("Enter"); g.keyboard.type("dos"); g.keyboard.press("Enter"); g.keyboard.press("Enter")
    B("ck"); g.keyboard.type("tarea"); g.keyboard.press("Enter"); g.keyboard.type("otra"); g.keyboard.press("Enter"); g.keyboard.press("Enter")
    B("ol"); g.keyboard.type("paso"); g.keyboard.press("Enter"); g.keyboard.type("paso dos"); g.keyboard.press("Enter"); g.keyboard.press("Enter")
    B("av"); g.keyboard.type("Peligro"); g.keyboard.press("Enter"); g.keyboard.type("alta tensión"); g.keyboard.press("Enter"); g.keyboard.press("Enter"); g.keyboard.type("Después"); g.keyboard.press("Enter")
    B("tab")
    g.keyboard.press("Tab"); g.keyboard.press("Tab"); g.keyboard.press("Tab"); g.keyboard.type("Engrasar"); g.keyboard.press("Tab"); g.keyboard.type("Mensual")
    g.click("[data-c='c-']"); g.click("[data-c='f+']"); g.keyboard.type("Limpiar"); espera()
    t = lee(g, 3)["txt"]
    L = [x for x in t.split("\n") if x]
    quiero = ["# Bomba", r"Texto # con \* raro y **fuerte** fin", "- uno", "- dos", "- [ ] tarea", "- [ ] otra", "1. paso", "2. paso dos", "> Peligro", "> alta tensión", "Después", "| Tarea | Responsable |", "|---|---|", "| Engrasar |  |", "| Limpiar |  |", "|  |  |"]
    comprobar(L == quiero, "escribir con los botones da el documento esperado")
    if L != quiero:
        print("     ", t.split("\n"))
    g.locator("#txt .ck li").first.scroll_into_view_if_needed()
    r = g.locator("#txt .ck li").first.bounding_box(); g.mouse.click(r["x"] - 15, r["y"] + 10); espera()
    comprobar("- [x] tarea" in lee(g, 3)["txt"], "la casilla se marca al tocarla")
    g.locator("#txt p", has_text="Después").click(); g.keyboard.type("ZZ"); g.keyboard.press("Control+z"); espera()
    comprobar("ZZ" not in lee(g, 3)["txt"] and "Despu" in lee(g, 3)["txt"], "Ctrl+Z deshace dentro del texto")
    g.keyboard.type("YY"); espera()
    comprobar(re.search("YY", lee(g, 3)["txt"]) is not None and not lee(g, 3)["txt"].endswith("YY"), "y el cursor sigue en su sitio")

    # imágenes
    png = g.evaluate("()=>{const c=document.createElement('canvas');c.width=2400;c.height=1200;const x=c.getContext('2d');for(let i=0;i<3000;i++){x.fillStyle=`hsl(${i*7},80%,50%)`;x.fillRect(Math.random()*2400,Math.random()*1200,80,80)}return c.toDataURL('image/png').split(',')[1]}")
    import base64
    g.evaluate(FIN)
    g.set_input_files("#fimg", {"name": "a.png", "mimeType": "image/png", "buffer": base64.b64decode(png)})
    g.wait_for_selector("#txt figure"); g.click("#txt figure img"); g.click("[data-c=w40]")
    g.click("#txt figcaption"); g.keyboard.type("Cuadro abierto"); espera()
    d = lee(g, 3); k = list(d["imgs"])
    comprobar(len(k) == 1 and f"![Cuadro abierto](img:{k[0]}|40)" in d["txt"] and max(d["imgs"][k[0]]["w"], d["imgs"][k[0]]["h"]) == 1500, "la imagen se guarda reducida, con pie y tamaño")
    comprobar(g.locator("#hojas image").count() == 1, "y sale en la hoja")
    comprobar(g.evaluate("()=>getSelection().toString()") == "", "meter una imagen no deja texto seleccionado que se pueda pisar")
    f = baja(lambda: g.click("#pdf"), "a.pdf")
    comprobar("Cuadro abierto" in subprocess.run(["pdftotext", f, "-"], capture_output=True, text=True).stdout and len(subprocess.run(["pdfimages", "-list", f], capture_output=True, text=True).stdout.splitlines()) >= 3, "y en el PDF")
    g.click("#txt figure img"); g.click("[data-c=fx]"); espera(); comprobar(not lee(g, 3)["imgs"], "al quitarla no ocupa sitio")
    g.click("#undo"); comprobar(len(lee(g, 3)["imgs"]) == 1, "y deshacer la recupera")
    g.reload(); comprobar(g.evaluate("()=>{const i=document.querySelector('#txt figure img');return i.decode().then(()=>i.naturalWidth)}") == 1500, "sigue al recargar")
    # escribir y cerrar enseguida no pierde nada
    g.evaluate(FIN); g.keyboard.type("RAPIDO"); g.reload(); comprobar("RAPIDO" in lee(g, 3)["txt"], "escribir y recargar al momento no pierde texto")

    # pegar
    g.evaluate(FIN); g.keyboard.press("Enter")
    g.evaluate("()=>{const d=new DataTransfer();d.setData('text/html','<h1 onclick=x()>Malo</h1><script>1</'+'script>');d.setData('text/plain','linea uno\\nlinea dos');document.querySelector('#txt').dispatchEvent(new ClipboardEvent('paste',{clipboardData:d,bubbles:true,cancelable:true}))}"); espera()
    comprobar(lee(g, 3)["txt"].endswith("linea uno\nlinea dos") and g.locator("#txt [onclick]").count() == 0, "pegar entra como texto limpio")

    # enlaces: uno por esquema
    g.click("[data-m=meta]"); g.fill("#m-plano", "D-009"); g.press("#m-plano", "Tab"); g.fill("#m-ref", "E-001"); g.press("#m-ref", "Tab")
    comprobar((lee(g, 0)["meta"]["ref"], lee(g, 2)["meta"].get("ref"), lee(g, 3)["meta"]["ref"]) == ("D-009", "", "E-001"), "al enlazar otro documento, el anterior se suelta")
    g.fill("#m-plano", "D-010"); g.press("#m-plano", "Tab")
    comprobar(lee(g, 0)["meta"]["ref"] == "D-010", "cambiar el número actualiza la referencia del esquema")

    # anexos
    n = g.locator("#hojas svg").count()
    comprobar(g.locator("#anx input").count() == 4 and g.locator("#anx input:checked").count() == 0, "anexos: dos hojas, bornas y materiales, sin marcar")
    g.check("#anx [value=h1]"); g.check("#anx [value=mat]")
    comprobar(g.locator("#hojas svg.anx").count() == 2 and g.locator("#hojas svg").count() == n + 2, "cada anexo, en otra hoja")
    f = baja(lambda: g.click("#pdf"), "b.pdf"); T = subprocess.run(["pdftotext", "-layout", f, "-"], capture_output=True, text=True).stdout
    S = re.findall(r"Page +\d+ size: +([\d.]+) x ([\d.]+)", subprocess.run(["pdfinfo", "-l", "9", f], capture_output=True, text=True).stdout)
    comprobar([float(a) > float(b) for a, b in S] == [False] * n + [True] * 2 and "Lista de materiales" in T and f"1 de {n + 2}" in T, f"PDF: {n} páginas en vertical y 2 en horizontal")
    g.click("#irref"); comprobar(g.is_visible("#cv") and "D-010" in g.text_content("#cv"), "abrir el esquema: su cajetín nombra el documento")
    comprobar(g.inner_text("#shsel").count("Materiales") == 1, "el esquema no cambia por los anexos")
    g.click("#docs [data-k=esquemas-v1-3]"); g.click("[data-p=exp]"); f = baja(lambda: g.click("[data-e=md]"), "d.md"); x = open(f, encoding="utf8").read()
    comprobar("(data:image/" in x and "img:" not in x, "el .md lleva las imágenes dentro")
    g.click("[data-p=pro]"); f = baja(lambda: g.click("#save"), "d.json"); o = json.load(open(f))
    o["imgs"][list(o["imgs"])[0]]["u"] = "javascript:alert(1)"
    g.set_input_files("#fopen", {"name": "x.json", "mimeType": "application/json", "buffer": json.dumps(o).encode()}); g.wait_for_timeout(300)
    comprobar(g.locator("#docs > span").count() == 3, "un archivo con una imagen que no lo es se rechaza")
    comprobar(not c.errores, f"sin errores de página {c.errores}")
fin()
