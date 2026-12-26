# kairo

回路, «circuito». Editor de esquemas eléctricos de maniobra y potencia que funciona en el navegador, en móvil y ordenador. Interfaz en castellano, catalán e inglés, con tema claro y oscuro.

**<https://oluengo.github.io/kairo/>**

## Uso

Abre la web, o `index.html` en un navegador. No hay que instalar ni compilar nada. Hace falta conexión para cargar el generador de PDF y la tipografía.

## Funciones

- En escritorio, menús arriba, panel lateral plegable y buscador de símbolos.
- Símbolos de estilo IEC: relés, contactos, temporizados, contactores, pulsadores, detectores, bornas, protecciones, motores, variador, arrancador suave, relé de seguridad, relé de nivel, PLC y toma de corriente.
- Cables y puentes de colores, con sección y numeración automática de hilos. Tipos propios para +24 V, +12 V, 0 V y señal sin tensión.
- Los cables se enganchan a los bornes y rodean los símbolos.
- Notas de varias líneas y líneas divisorias dentro del marco.
- Leyenda automática con los colores usados en cada hoja.
- Los cables siguen a los símbolos. También se mueven por tramos o por sus extremos.
- Selección múltiple, duplicado y copia entre hojas con etiquetas nuevas.
- Referencias cruzadas entre bobinas y contactos.
- Listado de bornas con conexiones, hilos y puentes.
- Revisión de errores de dibujo.
- Varios esquemas a la vez, en pestañas, y copia entre ellos.
- Un proyecto JSON se abre en una pestaña nueva o se añade al esquema abierto.
- Plantillas: arranque directo, inversor de giro, estrella-triángulo y dos bombas alternadas.
- Cajetín con logo y aviso opcional de uso interno, en castellano, catalán o inglés.
- Exportación a PDF en A4 o A3, siempre con fondo claro.
- Exportación a DXF (R12, por capas), SVG y PNG.
- Lectura y escritura de proyectos de [QElectroTech](https://qelectrotech.org) (`.qet`), con sus símbolos y conexiones.
- Importación de DXF de texto como fondo para calcar.

## Datos

El esquema se guarda en el navegador y no se envía a ningún servidor. «Guardar proyecto (JSON)» descarga una copia en JSON.

## Aviso

Las plantillas son orientativas. La revisión detecta fallos de dibujo, pero no comprueba si el circuito funciona ni si es seguro. Un técnico competente debe revisar cada esquema antes de montarlo.

## Dependencias

Se cargan desde jsDelivr: [jsPDF](https://github.com/parallax/jsPDF) 2.5.2 y [svg2pdf.js](https://github.com/yWorks/svg2pdf.js) 2.2.4.

## Licencia

[MIT](LICENSE).
