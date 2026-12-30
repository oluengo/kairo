<p align="center"><img src="icon.svg" width="96" alt="kairo"></p>

<h1 align="center">kairo</h1>

<p align="center"><b>Electrical control and power schematics, in your browser.</b></p>

<p align="center"><a href="https://oluengo.github.io/kairo/">Open the app</a> · <a href="https://github.com/oluengo/kairo/issues/new">Report a bug</a> · <a href="https://oluengo.github.io/">More apps</a></p>

<p align="center"><img src="docs/screenshot.webp" alt="kairo on a desktop, with a motor starter open" width="100%"></p>

**kairo** (回路, *circuit*) draws relay control and power schematics on your phone or computer. Free, no sign-up, nothing to install. In Spanish, Catalan and English, with light and dark themes.

## What it does

- **IEC-style symbols:** relays, contacts, timers, contactors, push buttons, sensors, terminals, protection, motors, variable speed drive, soft starter, safety relay, level relay, PLC and socket. On a computer, search them by name.
- **Wires and bridges** in colours, with cross-section and automatic wire numbers. Own types for +24 V, +12 V, 0 V and volt-free signals. They snap to pins, go around symbols and follow them when you move them.
- **Notes, boxes and dividing lines** inside the frame (drag a corner to resize them), and an automatic legend with the colours used on each sheet.
- **Cross-references** between coils and contacts, a **terminal list** with connections, wires and bridges, and a **check** for drawing mistakes.
- **Bill of materials:** one line per device, with quantity, type, description and part number. As the last sheet of the PDF and as CSV.
- **Several schematics at once**, in tabs, with copy and paste between them.
- **Templates:** direct-on-line starter, reversing starter, star-delta and two alternating pumps.
- **Technical documentation:** A4 documents in their own tab, with header, title block, headings, lists, tick boxes, tables, notices and images. Each one can be linked to a schematic and carry its sheets, terminal list or bill of materials at the end. PDF and Markdown.
- **Title block** with logo and an optional internal-use notice, in its own language.
- **Export:** PDF in A4 or A3 (always light, with the font embedded: Ω, Δ, φ, µ, ≥, ±…), DXF (R12, by layers), SVG and PNG.
- **[QElectroTech](https://qelectrotech.org):** opens and saves `.qet` projects with their symbols and connections.
- **Import** a text DXF as a background to trace over.

## Your data

The schematic is saved in your browser and is not sent to any server. The page loads nothing from other sites. If you change the same schematic in two browser tabs, kairo warns you before saving and keeps a copy of what gets replaced. **Save project (JSON)** downloads a copy.

## Please note

Templates are only a guide. The check finds drawing mistakes, but not whether the circuit works or is safe. A qualified person must review every schematic before it is wired.

## Run it yourself

Download the repository and open `index.html`. There is nothing to build and it works offline.

Tests (Python, with Chrome and `poppler-utils`):

```
pip install playwright
for t in tests/version.py tests/flujo.py tests/pdf.py tests/pestanas.py tests/edicion.py tests/materiales.py tests/cajas.py tests/borrar.py tests/documentos.py; do python3 $t; done
```

After changing `kairo.js`, run `python3 tests/version.py --pon`.

## Credits

Made with [jsPDF](https://github.com/parallax/jsPDF), [svg2pdf.js](https://github.com/yWorks/svg2pdf.js), [Inter](https://github.com/rsms/inter) and [Liberation Sans](https://github.com/liberationfonts/liberation-fonts). They are in `lib/`, with their [licenses](lib/LICENSES.md).

## License

[MIT](LICENSE).
