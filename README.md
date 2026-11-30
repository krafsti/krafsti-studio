# Krafsti Studio

**Herramienta de diseño para cortadoras láser e impresoras UV, en un solo archivo, gratis y sin internet.**

### ▶ [Abrir Krafsti Studio en el navegador](https://krafsti.github.io/krafsti-studio/)

*Funciona en el navegador, sin instalar nada. Para usarla sin internet, descarga `index.html` (más abajo).*

Hecha en casa por Aaron (Krafsti) con ayuda de Claude, al principio para su papá y su cortadora láser. Ahora la usan los dos para diseñar llaveros, letreros, plantillas, grabados y piezas para la impresora UV eufyMake.

> *English:* Krafsti Studio is a free, offline, single-file design tool for laser cutters (LightBurn, LaserGRBL, xTool) and UV printers. It traces images to SVG, removes backgrounds, and has a small layer editor with text, shapes, a pen tool, boolean operations and text on a path. The interface is in Spanish. Free for non-commercial use; anything you make with it is yours to sell (see [LICENSE.md](LICENSE.md)).

## Cómo se usa

1. **En línea:** ábrela en **[krafsti.github.io/krafsti-studio](https://krafsti.github.io/krafsti-studio/)**.
   **Sin internet:** descarga **[`index.html`](index.html)** (botón «Download raw file») y ábrelo con doble clic.
2. Mejor en **Chrome** o **Edge**: con ellos se puede guardar el proyecto en una carpeta.
3. Pulsa **Guía**, arriba, y elige lo que quieres hacer: la guía te lleva paso a paso y señala cada botón.

No hay que instalar nada. El archivo descargado funciona sin internet: las fuentes y todo lo demás van dentro.

## Aplicación para Windows y Linux

En **[Releases](https://github.com/krafsti/krafsti-studio/releases/latest)** están los instaladores:
- **Windows:** el archivo que termina en `_x64-setup.exe`. Si Windows avisa de que «protegió su PC», pulsa «Más información» y luego «Ejecutar de todas formas».
- **Linux:** el `.AppImage` (casi cualquier distribución) o el `.deb` (Ubuntu, Debian y parecidas).

La aplicación se abre en su propia ventana y avisa sola cuando hay una versión nueva. Dentro de ella, guardar y elegir carpetas usa las ventanas de tu sistema (sin avisos de permisos).

### Conectar con asistentes de IA (MCP)

La aplicación puede dejar que un asistente de tu ordenador (**Claude Desktop** o la **aplicación de ChatGPT**) maneje Krafsti Studio: crear textos y formas, unir y restar, poner un texto alrededor de un círculo, exportar el SVG o guardar. Va **apagado** hasta que lo enciendes con el botón **Asistentes** de arriba, y solo acepta programas del propio ordenador. Esa misma ventana explica cómo añadirlo en cada asistente (es el propio programa con `--mcp`):
- **Claude Desktop:** Ajustes → Desarrollador → Editar configuración, y se añade `krafsti-studio` con la ruta del programa y `--mcp`.
- **ChatGPT (aplicación de escritorio, vale la cuenta gratuita):** Settings → MCP servers → Add → Add MCP server → Type **STDIO**, «Command to launch» la ruta del programa y «Arguments» `--mcp`. Se usa desde el modo **Work**.

Revisa siempre números y nombres antes de imprimir: el asistente puede equivocarse al leerlos de una imagen. Luego basta con pedir, por ejemplo: «hazme un llavero circular de 40 mm con “Lucía” arriba y un agujero para la anilla».

## Qué hace

- **Vectorizar**: pasa un dibujo, logo o foto a SVG para la láser, con medidas reales en milímetros. Tiene modos de grabado, corte, silueta, líneas, capas de madera, ilustración (hasta 24 tonos), plantillas de estarcido y mapa de relieve para la eufyMake.
- **Retocar**: quita el fondo de una foto o borra manchas, con varita, pincel, lazo, rango de color y retoque del borde. **Quitar fondo con IA** (desde la 1.38): reconoce la figura (persona, animal, objeto o dibujo) y quita lo demás, dentro del propio ordenador; la primera vez descarga el modelo (unos 100 MB, una sola vez) y después funciona sin internet.
  - (1.42) **Pintar**: pincel (duro o difuso), lápiz, dedo, desenfocar, tampón de clonar y bote de pintura, con presión de tableta y una **zona de trabajo** marcada con el lazo para no salirse.
- **Componer**: un pequeño editor de capas.
  - **Base alrededor** (desde la 1.39): la pieza de borde redondeado que rodea el diseño, con agujeros para colgar; es la línea de corte. Con **Exportar para láser + eufyMake** salen el SVG de corte para LightBurn y el PNG en color para eufyMake Studio, del mismo tamaño (con sangrado y varias copias por hoja).
  - **Importar dibujos vectoriales** SVG, PDF e Illustrator (.ai) como formas editables.
  - (1.41) **Pieza escaneada**: del escaneo de una pieza ya cortada (escáner de cama), su silueta a medida real como **recorte maestro**; **máscaras** que recortan todas las capas de debajo o solo la de debajo.
  - (1.43) **Para imprenta (CMYK)**: «Exportar PDF CMYK» a la medida real, a 300 ppp o más, con el perfil de color dentro (GRACoL 2013 de inicio, SWOP, GRACoL sin estucar o el perfil .icc de tu imprenta), y «Ver cómo saldrá impreso». El motor de color (Little CMS) y el perfil se descargan una vez (carpeta `color/`).
  - (1.40) Las capas **encadenadas** se mueven, escalan y giran juntas; **suavizar puntos** de un trazo; **convertir** una imagen en trazo (silueta o por colores) y un trazo, forma o texto en imagen; **paquete .zip** con todo el proyecto para mandarlo por email.
  - Textos con 21 fuentes, en arco, alrededor de un círculo o siguiendo una línea.
  - Formas, pluma con curvas y trazados guardados.
  - Selecciones y varita.
  - **Unir y restar formas**, para contornos limpios.
  - Sombras, desenfoque, ajustes de color y niveles, paleta del proyecto.
  - Lienzo circular para llaveros, reglas, guías e imanes.
  - Guarda el proyecto y exporta PNG, JPG o SVG, este último «como se ve» o «solo contornos» para cortar.
- En **Vectorizar** también se guarda el trabajo (imagen, tonos, grupos y láminas) para seguir otro día.
- **Convertir formato**: de SVG a PNG o JPG.

## Licencia

**Gratis para usar, copiar, cambiar y compartir sin fines comerciales.** No se puede vender la herramienta ni cobrar por ella. **Lo que hagas con ella es tuyo**: las piezas y diseños que hagas los puedes vender. Los detalles están en [LICENSE.md](LICENSE.md): PolyForm Noncommercial 1.0.0 con un permiso adicional para lo que fabriques.

Las fuentes y las librerías que lleva dentro tienen sus propias licencias: [AVISOS-TERCEROS.md](AVISOS-TERCEROS.md).

## Novedades

Las versiones y sus cambios están en [NOVEDADES.md](NOVEDADES.md).

## Para quien quiera tocar el código

- Todo está en `index.html`: un solo archivo con los estilos, la página y el código. Al principio del archivo hay un comentario que explica sus partes.
- **La aplicación de escritorio** está hecha con [Tauri](https://tauri.app) y vive en `src-tauri/`: abre `index.html` en su propia ventana. `src-tauri/src/lib.rs` lee y escribe archivos y carpetas; `src-tauri/src/mcp.rs` es la conexión con asistentes (servidor MCP en `http://127.0.0.1:47321/mcp` y el puente `--mcp` por stdio), y sus herramientas se describen en `src-tauri/src/herramientas_mcp.json` y se hacen en `index.html` (busca «asistentes (MCP, 1.34)»). Para publicar, se lanza a mano «Publicar la aplicación» en la pestaña Actions (o se sube una etiqueta `v*`): GitHub fabrica los instaladores y los publica en Releases con la etiqueta `v` + la versión de la aplicación (`.github/workflows/publicar.yml`). La versión tiene que coincidir en `src-tauri/tauri.conf.json`, `src-tauri/Cargo.toml` y `package.json`. Para compilarla en tu ordenador: `npm ci` y `npx tauri build`.
- **Pruebas automáticas**: `pruebas/pruebas_krafsti.py` comprueba en Chrome lo importante de la herramienta (unas 74 cosas), sin internet.

  ```
  pip install playwright
  playwright install chromium
  python3 pruebas/pruebas_krafsti.py index.html
  ```

  Tiene que terminar con «… bien, 0 mal».
