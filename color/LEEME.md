# Color de imprenta (CMYK) de Krafsti Studio

Krafsti Studio descarga estos archivos **una sola vez**: el motor y el perfil elegido, la primera vez que se pulsa «Guardar PDF CMYK» o «Ver cómo saldrá impreso» (Componer › Guardar › Para imprenta). Los guarda en el propio ordenador y después funciona sin internet.

| Archivo | Qué es | Licencia |
|---|---|---|
| `lcms.iife.js`, `lcms.wasm` | **Little CMS 2.16** (Marti Maria, https://github.com/mm2/Little-CMS) compilado para el navegador por **lcms-wasm 1.0.5** (Matt DesLauriers, https://github.com/mattdesl/lcms-wasm). `lcms.wasm` es el del paquete, sin cambios; `lcms.iife.js` es su `dist/lcms.js` empaquetado con esbuild como script normal (`--format=iife --global-name=krLCMS`), sin cambiar el código. | MIT (`LICENSE-littlecms.txt` y `LICENSE-lcms-wasm.md`) |
| `GRACoL2013_CRPC6.icc` | GRACoL 2013, papel estucado (CGATS21-2 CRPC6). El perfil de inicio. | Idealliance (ver abajo) |
| `GRACoL2013UNC_CRPC3.icc` | GRACoL 2013 sin estucar (CGATS21-2 CRPC3). | Idealliance |
| `SWOP2013C3_CRPC5.icc` | SWOP 2013 C3 (CGATS21-2 CRPC5), revistas y rotativa. | Idealliance |

Los tres perfiles son los originales de Idealliance, sin cambios, tal como los reparte Debian (paquete `icc-profiles` 2.6, carpeta `IDEAlliance/`). Cada uno lleva dentro su licencia: «Copyright X-Rite, Inc. This profile is made available by IDEAlliance, with permission of X-Rite, Inc., and may be used, embedded, exchanged, included in commercial software and shared without restriction. It may not be altered without written permission of IDEAlliance except for single site use.»

Los perfiles europeos de la ECI (por ejemplo PSO Coated v3 o ISO Coated v2) **no** van aquí, porque su licencia no deja repartirlos. Se descargan gratis de https://www.eci.org y se cargan con «Cargar el perfil de mi imprenta (.icc)…».
