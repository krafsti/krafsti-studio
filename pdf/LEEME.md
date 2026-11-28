# Lector de PDF de Krafsti Studio

Krafsti Studio lo descarga **una sola vez**, la primera vez que se importa un PDF o un archivo de Illustrator (.ai) en Componer («Importar dibujo vectorial»), y lo guarda en el propio ordenador. Después funciona sin internet.

| Archivo | Qué es | Licencia |
|---|---|---|
| `pdf.min.js`, `pdf.worker.min.js` | **pdf.js 3.11.174** (Mozilla, https://github.com/mozilla/pdf.js), sin cambios. Se usa su traductor de página a SVG (`SVGGraphics`) y se abre siempre con `isEvalSupported: false`. | Apache 2.0 (`LICENSE-pdfjs.txt`) |
