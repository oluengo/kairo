"""KAI-001: el PDF lleva todos los símbolos y se exporta sin conexión. Necesita pdftotext (poppler-utils)."""
import os, re, subprocess, tempfile
from comun import navegador, comprobar, fin

TEXTO = "R=10 Ω Δt φ ≥ 5 µF ±10 °C"
MAS = "≤ Ω μ ² ½ → ≠ ∞ ⌀ ŀ € ×"

with navegador(accept_downloads=True) as (c, url), tempfile.TemporaryDirectory() as tmp:
    g = c.new_page()
    g.goto(url)
    g.click("[data-m=meta]")
    g.fill("#m-maniobra", TEXTO)
    g.press("#m-maniobra", "Tab")
    g.fill("#m-cliente", MAS)
    g.press("#m-cliente", "Tab")
    for tam in ("a4", "a3"):
        g.evaluate("v=>{const s=document.getElementById('size');s.value=v;s.dispatchEvent(new Event('change'))}", tam)
        try:
            with g.expect_download() as d:
                g.click("#pdf")
        except Exception:
            comprobar(False, f"{tam}: exporta sin conexión (aviso: {g.inner_text('#msg')})")
            continue
        f = os.path.join(tmp, tam + ".pdf")
        d.value.save_as(f)
        txt = subprocess.run(["pdftotext", "-layout", f, "-"], capture_output=True, text=True).stdout
        comprobar(TEXTO in txt, f"{tam}: «{TEXTO}» sale entero")
        for s in MAS.split():
            comprobar(s in txt, f"{tam}: {s}")
        for s in ("KM1", "Emergencia", "2 de 4", "Tensión de mando"):
            comprobar(s in txt, f"{tam}: {s}")
        xml = subprocess.run(["pdftohtml", "-xml", "-stdout", "-i", f], capture_output=True, text=True).stdout
        fuentes = set(re.findall(r'<fontspec [^>]*family="([^"]+)"', xml))
        comprobar(bool(fuentes) and all("kairo" in x.lower() for x in fuentes), f"{tam}: todo el texto con la fuente incrustada {fuentes}")
        caja = subprocess.run(["pdftotext", "-bbox", f, "-"], capture_output=True, text=True).stdout
        borde = lambda t: float(re.search(r'xMax="([\d.]+)"[^>]*>' + t + "<", caja)[1])
        comprobar(abs(borde("S0") - borde("Emergencia")) < 1, f"{tam}: el texto alineado a la derecha acaba donde debe")
    comprobar(not c.errores, f"sin errores de página {c.errores}")
fin()
