"""KAI-002: dos pestañas del navegador con el mismo proyecto no se pisan."""
import json
from comun import navegador, comprobar, fin


def escribe(g, campo, texto):
    g.is_visible("#p-meta") or g.click("[data-m=meta]")
    g.fill("#m-" + campo, texto)
    g.press("#m-" + campo, "Tab")


meta = lambda g, k="esquemas-v1": (json.loads(g.evaluate("k=>localStorage.getItem(k)", k) or "null") or {}).get("meta", {})
copia = lambda g: json.loads(g.evaluate("localStorage.getItem('esquemas-copia')") or "null")

with navegador(ignore_https_errors=True) as (c, url):
    def par():
        for x in list(c.pages):
            x.close()
        z = c.new_page(); z.goto(url); z.evaluate("localStorage.clear()"); z.close()
        a, b = c.new_page(), c.new_page()
        a.goto(url); b.goto(url)
        return a, b

    a, b = par()
    escribe(a, "cliente", "ANA")
    b.wait_for_selector("#conf:not([hidden])")
    comprobar(not a.is_visible("#conf"), "quien guarda no recibe el aviso")
    comprobar("cambiado en otra pestaña" in b.inner_text("#conf"), "la otra pestaña avisa")
    escribe(b, "autor", "BRUNO")
    comprobar(meta(a).get("cliente") == "ANA" and not meta(a).get("autor"), "con el aviso puesto no guarda encima")
    b.click("#cfload")
    comprobar(b.input_value("#m-cliente") == "ANA" and not b.is_visible("#conf"), "«Cargar lo nuevo» trae lo de la otra")
    comprobar(copia(b)["st"]["meta"]["autor"] == "BRUNO", "y guarda copia de lo que había aquí")
    escribe(b, "revisado", "OK")
    a.wait_for_selector("#conf:not([hidden])")
    comprobar(meta(b).get("revisado") == "OK" and meta(b).get("cliente") == "ANA", "después vuelve a guardar con normalidad")

    a, b = par()
    escribe(a, "cliente", "ANA")
    b.wait_for_selector("#conf:not([hidden])")
    escribe(b, "autor", "BRUNO")
    b.click("#cfkeep")
    comprobar(meta(b).get("autor") == "BRUNO", "«Quedarme con esto» guarda lo de esta")
    comprobar(copia(b)["st"]["meta"]["cliente"] == "ANA", "con copia de lo que ha sustituido")
    a.wait_for_selector("#conf:not([hidden])")
    comprobar(a.input_value("#m-cliente") == "ANA", "la otra también recibe el aviso y conserva lo suyo")
    b.click("[data-p=pro]"); b.click("#copia")
    comprobar(b.locator("#docs > span").count() == 2 and b.input_value("#m-cliente") == "ANA", "«Abrir la copia anterior» la abre en pestaña nueva")

    # el aviso del navegador puede no llegar (pestaña dormida): se mira también al guardar
    a, b = par()
    b.evaluate("addEventListener('storage',e=>e.stopImmediatePropagation(),true)")
    b.reload()
    b.evaluate("localStorage.setItem('esquemas-v1',JSON.stringify({...JSON.parse(localStorage.getItem('esquemas-v1')||'null')||{sheets:[{n:'X',parts:[],wires:[]}]},meta:{cliente:'OTRA'}}))")
    escribe(b, "autor", "BRUNO")
    comprobar(meta(b).get("cliente") == "OTRA" and b.is_visible("#conf"), "si no llega el evento, no guarda encima")

    # esquemas nuevos en las dos pestañas a la vez
    a, b = par()
    escribe(a, "cliente", "ANA"); b.click("#cfload")
    for g, t in ((a, "NUEVO-A"), (b, "NUEVO-B")):
        g.click("[data-p=pro]"); g.click("#newdoc"); escribe(g, "maniobra", t)
    n = c.new_page(); n.goto(url)
    nombres = n.inner_text("#docs")
    comprobar("NUEVO-A" in nombres and "NUEVO-B" in nombres, "dos esquemas nuevos a la vez: se conservan los dos")

    # una sola pestaña: todo igual que siempre
    a, b = par(); b.close()
    escribe(a, "cliente", "SOLA"); a.click("#undo"); a.click("#redo"); a.reload()
    a.click("[data-m=meta]")
    comprobar(a.input_value("#m-cliente") == "SOLA" and not a.is_visible("#conf") and copia(a) is None, "con una pestaña no avisa ni hace copias")
    comprobar(not c.errores, f"sin errores de página {c.errores}")
fin()
