# Lector de fotos HEIC de Krafsti Studio

Krafsti Studio lo descarga **una sola vez**, la primera vez que se abre una foto de iPhone (.heic), y lo guarda en el propio ordenador. Después funciona sin internet. Las fotos no salen del ordenador.

| Archivo | Qué es | Licencia |
|---|---|---|
| `libheif.js`, `libheif.wasm` | **libheif 1.23.7** (https://github.com/strukturag/libheif) con **libde265**, en el paquete **libheif-js 1.23.7** (https://github.com/catdad-experiments/libheif-js), sin cambios. | LGPL 3.0 (`LICENSE-libheif.txt`) |

Son archivos aparte de `index.html`: se pueden cambiar por otra versión compatible (`window.KRAFSTI_HEIC_BASE` dice de dónde se descargan).
