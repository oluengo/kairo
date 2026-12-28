"""index.html pide kairo.js?v=<huella>: si cambia el código, el navegador no usa el que tenía guardado.

python3 tests/version.py          comprueba la huella
python3 tests/version.py --pon    la actualiza (tras cambiar kairo.js)
"""
import hashlib, os, re, sys

raiz = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
html = os.path.join(raiz, "index.html")
v = hashlib.sha256(open(os.path.join(raiz, "kairo.js"), "rb").read()).hexdigest()[:10]
s = open(html, encoding="utf8").read()
n = re.sub(r'src="kairo\.js(\?v=\w+)?"', f'src="kairo.js?v={v}"', s)
if "--pon" in sys.argv:
    open(html, "w", encoding="utf8").write(n)
elif s != n:
    print("FALLO la huella de kairo.js no está al día: python3 tests/version.py --pon")
    raise SystemExit(1)
print(f"bien  kairo.js?v={v}")
