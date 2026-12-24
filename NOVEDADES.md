# Novedades de Krafsti Studio

## 1.79 — 2026-12-23
- **Bosquejo 3D (nuevo).** Dibuja piezas a medida exacta, como en Fusion 360 o SolidWorks: línea continua, arco suave, rectángulo, círculo y esquinas redondeadas. Las medidas se quedan puestas y, al cambiar una, lo demás se recoloca solo. Está en **Añadir › Bosquejo 3D** y funciona sin internet.
- **Reglas** que se ponen solas al dibujar (recto, unido, suave) o a mano: paralelas, ángulo recto, iguales, centrar, anclar. Lo cerrado por dentro es un agujero.
- **Al terminar** queda como una capa con grosor y línea de corte: sale en STL, 3MF, SVG y DXF. Se vuelve a abrir con **Editar el bosquejo**, y **Llevar a Ilustración** hace una copia como trazo normal.
- **Cantos con bisel o redondeados** en cualquier pieza 3D (bosquejos, letras y formas): arriba y abajo por separado, con o sin los agujeros. Si no cabe, dice la medida máxima. Se ven en la vista 3D y salen en STL y 3MF.
- **Asistentes de IA:** `crear_bosquejo` y `cambiar_bosquejo` (40 herramientas).
- **Revisión general de la aplicación.** Los proyectos y los SVG que vienen de otras personas se revisan al abrirlos: no pueden ejecutar nada ni pedir nada a internet. En la aplicación de escritorio, guardar ya no puede dejar un archivo a medias si se va la luz. Gasta menos memoria al abrir varios proyectos y al usar la vista 3D.

## 1.78 — 2026-12-23
- **Plancha: piezas encajadas.** «Colocar en la plancha» mete unas piezas en los huecos de otras siguiendo su contorno, respeta la separación y dice cuánto material ahorras. Se puede quitar para tenerlas en filas.
- **El topper, de pie en la tarta.** La Vista previa 3D lo enseña clavado y dice cuánto entra la estaca. En «Ver» se elige tumbada, de pie o en una tarta, y se cambia el color de la tarta.
- **Asistentes de IA:** `colocar_en_plancha` encaja y `vista_3d` admite `vista` (tumbada, de_pie o tarta).

## 1.77 — 2026-12-23
- **Convertir piezas 3D: OBJ y 3MF a STL.** Una o muchas a la vez, en milímetros, con la medida y una vista de la pieza en su ficha. Entiende los 3MF de Bambu Studio y OrcaSlicer, con cada pieza en su sitio. Si un OBJ viene en metros o pulgadas, se elige ahí mismo.
- **Asistentes de IA:** `convertir_archivos` también pasa a STL.

## 1.76 — 2026-12-23
- **Pegatinas con el contorno más suave.** El recorte sale sin dientes ni picos, con la línea oscura y el borde blanco redondeados. El control nuevo «Contorno más suave» dice cuánto.
- **«Llevar a Componer con su corte ✂»:** la pegatina llega a Componer con su línea de corte ya puesta, lista para la láser y la eufyMake.
- **Asistentes de IA:** ya manejan Retocar: `estilo_pegatina`, `pasar_a_lineas` y `ampliar_imagen` (38 herramientas).

## 1.75 — 2026-12-23
- **Abre los PSD de Photoshop con sus capas:** nombre, sitio, opacidad, modo de fusión, visibilidad y sombra paralela; los grupos entran como carpetas. Las formas de color liso quedan editables y los textos entran como imagen. También PSB, 16 bits, grises y CMYK (con color aproximado). Lo que no se puede traer, lo dice.
- **Exporta PSD con todas las capas**, para Photoshop, Photopea, GIMP, Krita o Affinity.
- **Convertir, Vectorizar y Retocar** aceptan PSD: usan la imagen tal como se ve.
- **Asistentes de IA:** `anadir_imagen` trae un PSD por capas y `exportar` los saca.

## 1.74 — 2026-12-23
- **Galería de Plantillas con fotos.** Cada plantilla (topper, llavero, imán, pin, posavasos, pendientes y adorno) se ve como una pieza terminada, en lugar del dibujo esquemático.
- **Nuevo ejemplo en Vectorizar:** un colibrí de colores planos.

## 1.73 — 2026-12-22
- **Convertir dibujos.** Formatos nuevos de salida, **SVG** y **DXF**, y de entrada, **DXF** e Illustrator (.ai):
  - **DXF, PDF o AI a SVG**, limpio y a su medida, para LightBurn o Inkscape.
  - **SVG, PDF o AI a DXF** para AutoCAD, Fusion o una CNC: en milímetros, con arcos de verdad (no rayitas) y una capa por color.
  - **SVG a PDF** con las líneas nítidas a cualquier tamaño. Si lleva textos o fotos, va como imagen para que no se pierda nada, y lo dice.
- **Componer abre planos DXF.** Las líneas sueltas que se tocan se unen en un contorno. Si el archivo no dice sus unidades, pregunta.
- **Exportar DXF** desde Componer: los contornos del diseño, letras incluidas.
- **Asistentes de IA:** `anadir_dibujo` (35 herramientas), y DXF en `exportar` y `convertir_archivos`. Dos recetas más en la Guía.

## 1.72 — 2026-12-22
- **Convertir, mucho más completo.** Ya no hacen falta webs que piden registrarse: todo se hace en el ordenador y nada se sube.
  - **Fotos de iPhone (HEIC)** a JPG, PNG o lo que quieras. También se abren directamente en Componer, Vectorizar y Retocar. La primera vez descarga un lector de 1,5 MB.
  - **Fotos en un PDF**, en el orden que digas y con hoja a su medida, Carta o A4; y **PDF a imágenes**, eligiendo las páginas.
  - **Fotos más ligeras:** lado mayor y peso máximo. La ficha dice cuánto pesaba y cuánto pesa.
  - **Sin datos ocultos:** se quitan siempre, y si la foto llevaba tu ubicación te avisa.
  - Formatos nuevos: **PDF, TIFF, BMP, GIF e ICO**. Cada uno dice para qué sirve.
  - Muchos a la vez, a una carpeta o en un **.zip**. Nunca pisa la foto original.
- **Asistentes de IA:** dos herramientas nuevas (34 en total): `convertir_archivos` y `anadir_pdf`. Y cuatro recetas más en la Guía.

## 1.71 — 2026-12-22
- **Añadir, más ordenado:** primero la imagen, pegar e importar un dibujo; después las formas y el texto; y luego plantillas, patrones y piezas.
- **Calco en la lista de capas:** un botón junto al ojo y al candado deja la capa al 50 % para dibujar encima, y otro toque la devuelve a como estaba. Ahora se guarda con el proyecto y se puede deshacer.
- **PDF con varias páginas:** se abre una ventana con las páginas en pequeño para elegir una o varias, y si entran como imagen o como dibujo editable. Arreglado: un PDF con fotos dentro daba error.
- **Personalizar** (botón nuevo junto a la Guía): colores de la ventana claros, intermedios, oscuros o como el sistema.
- **Tu firma:** nombre, marca, web y derechos dentro de los archivos que exportas (SVG, PNG, JPG, PDF, 3MF y proyecto). Viene vacía y no se ve en el dibujo.

## 1.70 — 2026-12-22
- **Patrones:** botón nuevo en Añadir, con la muestra en vivo. Repite un motivo (una forma, un dibujo o una capa tuya, también una foto) en **rejilla**, recta o al tresbolillo, o en **círculo**.
- **Mallas para cortar:** el patrón puede agujerear una capa. Solo entran los motivos enteros, con el margen que digas hasta el borde; la separación es la pared que queda. Con hexágonos al tresbolillo sale un panal.
- **Rompecabezas:** corta en piezas una foto, una forma cualquiera, el lienzo o una medida. Para la **láser**, líneas de corte que se recorren una sola vez, y el borde al final; para la **impresora 3D**, las piezas sueltas con su grosor y su holgura. Los pedacitos del borde se unen a la pieza de al lado. Tres estilos de pieza: clásico, cola de milano y ondas. Con el lienzo redondo, o si la foto se sale, se adapta a lo que se ve.
- **El rompecabezas en la Vista previa 3D:** cada pieza con su grosor, su canto y la foto encima. Se tocan para levantarlas, se separan con una barra y se desmontan y montan con un botón.
- **Cambiar el patrón…** (pestaña Capa) lo rehace con otras medidas, sin empezar de nuevo.
- El asistente de IA también: herramienta nueva `crear_patron` (32 herramientas). Recetas nuevas en la Guía: «Repetir un dibujo: patrones y mallas para cortar» y «Rompecabezas con una foto».

## 1.69 — 2026-12-21
- **Cotas, a la manera de Fusion 360:** botón «Cotas» encima del lienzo. Se ven las medidas de formas (ancho, alto, Ø, R), de cada lado de un trazo y de los textos, y la distancia entre dos capas. Un clic en una medida y se escribe la exacta.
- **Agujeros a medida** (después de «Restar»): Ø, distancia a la pared, «Centrar» y la misma separación entre los de una fila («hueco» o «Repartir agujeros»). En las rejillas se acota uno; un clic en otro lo cambia.
- **Redondear esquinas** de un trazo eligiendo las que quieras, con su radio (R) siempre editable; 0 vuelve a la esquina viva. «Restar» y «Unir» conservan los redondeos.
- **Ventanita «Puntos»:** botones para elegir varios puntos, moverlos juntos, agruparlos y redondear, sin atajos de teclado.
- **Papel de la capa** (pestaña Capa): «Pieza» (se corta o se levanta en 3D) o «Pegatina» (solo se imprime encima).
- **Pluma:** en una forma con varios agujeros o ranuras, tocar la línea de otra solo la elige, sin añadir puntos; el siguiente toque ya los añade. Las líneas largas responden en todo su recorrido.
- El asistente de IA también: `ver_diseno` da las cotas y `cambiar_capa` las cambia (lados, diámetro, radios, agujeros, grupos de puntos y papel). Recetas nuevas en la Guía: «Medidas exactas con cotas» y «Mover varios puntos a la vez».

## 1.68 — 2026-12-15
- **Calco (50 %):** casilla encima de «Opacidad» en la pestaña Capa. Al marcarla, la capa se ve a medias para calcar lo de detrás; al desmarcarla vuelve a la opacidad que tenía. Mientras haya alguna capa en calco se ve «⚠ Calco activo», y al guardar o exportar avisa (sin impedirlo).
- **Guardar una copia…:** en Proyecto, junto a «Guardar como archivo…». Propone «nombre (copia)», «(copia 2)»… y deja cambiar el nombre antes de guardar como archivo nuevo.
- **Proyectos recientes:** en Proyecto, debajo de «Abrir», los 4 últimos proyectos abiertos o guardados, con su fecha. Un clic los vuelve a abrir (en la app, por su ruta; en Chrome y Edge, pidiendo permiso); «Vaciar» borra la lista.

## 1.67 — 2026-12-11
- **Piezas 3D por separado, boca abajo:** al exportar las piezas por separado (3MF «Por separado» y el STL de cada pieza), cada una sale volteada, con la cara que se ve contra la cama, para que quede lisa. En el laminador las letras se leen en espejo, como mirando el letrero por detrás: es lo correcto. Es un giro, no un espejo: la pieza impresa sale bien. Lo montado (para imprimir en varios colores) no cambia. Casilla para quitarlo en Exportar › Impresora 3D.
- **Laminadores:** los textos nombran Bambu Studio, OrcaSlicer y PrusaSlicer (Cura ya no).
- **Recortar el lienzo a mano:** botón «Recortar lienzo» abajo en Componer. Salen tiradores en las esquinas y los lados del lienzo; al arrastrar se ve la medida en mm (se pega a los bordes de ahora; Alt para que no). Se puede encoger o agrandar, y mover el recuadro entero. «A lo dibujado» lo ajusta a todo lo que se ve. Aceptar (Intro) o Cancelar (Esc); las capas no se mueven de su sitio. Un paso de deshacer.
- **Estilo pegatina con el borde blanco liso:** el contorno sale redondeado, sin escalones, como un troquel, con el canto suavizado; las muescas estrechas entre letras y los huecos cerrados se rellenan.
- El asistente de IA también: `exportar` stl/3mf con `boca_abajo` (sí por defecto) y `cambiar_lienzo` con `recortar_a_lo_dibujado` (y `holgura_mm`). Receta nueva «Recortar el lienzo a mano» y paso nuevo en «Construir una pieza en 3D».

## 1.66 — 2026-12-09
- **Nombres para las capas:** doble clic en el nombre de una capa en la lista y se escribe ahí mismo (Intro guarda, Esc deja como estaba). También con **F2**, con el botón «Cambiar nombre» del pie de la lista o en la casilla **Nombre de la capa**, arriba de la pestaña Capa. Vacío vuelve al nombre de siempre. Las fotos ya no se quedan con el nombre de la cámara.
- **Carpetas con color:** el redondelito de la fila de una carpeta le pone un color (rojo, naranja, amarillo, verde, azul, violeta, rosa o gris); la carpeta y sus capas quedan marcadas con una franja de ese color. Su nombre también se cambia ahí mismo, con doble clic.
- **Trazados con nombre a la vista:** botón «Cambiar nombre» en la pestaña Trazados (y doble clic en el nombre, ahí mismo).
- **Candado de la proporción** en la pestaña Capa, debajo de Ancho y Alto: 🔒 cerrado (lo normal), ancho y alto van juntos; 🔓 abierto, cada uno por su lado, en las casillas y tirando de una esquina. Mayúsculas al tirar hace lo contrario de lo que diga el candado. Vale para formas, trazos, imágenes y textos (no para los textos alrededor del círculo o sobre una línea). Cada capa guarda el suyo, y una imagen o un texto deformado tiene «Quitar la deformación».
- **Pestañas de arriba más limpias:** Componer, Vectorizar, Retocar y Convertir sin las letras pequeñas; la explicación sale al pasar el ratón.
- El asistente de IA también: `cambiar_capa` con `nombre` y con `mantener_proporcion` (para estirar o aplastar con `ancho_mm` y `alto_mm`). Recetas nuevas en la Guía: «Poner nombre y color a las capas» y «Estirar o aplastar una capa (proporción libre)».

## 1.65 — 2026-12-07
- **Construir en 3D, capa por capa** (como el boceto y la extrusión de un programa de CAD, pero sencillo): en la pestaña Capa, **🧊 Pieza 3D** con su **grosor** y a qué **altura empieza** (apoyada sola encima de lo que tiene debajo, o a mano: en la cama, más arriba o hundida). Vale para formas, trazos, **textos sin convertirlos** e imágenes (su silueta).
- **La Vista previa 3D sirve para construir:** se toca una pieza (o su botón) y se le cambia el grosor o se sube y baja con − y + al momento. «Construir en 3D» convierte todas las capas en piezas de una vez.
- **Salidas con las piezas separadas:** STL del conjunto montado y uno por pieza, tumbada; 3MF **montado** (cada pieza a su altura y con su color, para imprimir en varios colores) o **por separado** (tumbadas en la cama, para imprimir y pegar).
- El asistente de IA también: `cambiar_capa` con `pieza_3d`, `grosor_mm` y `altura_mm`; herramienta nueva `vista_3d` para ver cómo queda; `exportar` stl/3mf con las piezas (31 herramientas). Receta nueva en la Guía: «Construir una pieza en 3D».
- Arreglos de la app de Linux: a veces una imagen recién abierta se vectorizaba a medias o en blanco (ahora se espera a que esté lista del todo), y la vista que recibe el asistente al vectorizar salía desplazada.

## 1.64 — 2026-12-07
- **La IA gasta mucha menos memoria.** Antes, cada IA (quitar fondo, ampliar, líneas, tocar objeto, profundidad) abría su propio motor y no lo cerraba nunca: usadas las cinco, la app llegaba a ocupar unos 4 GB. Ahora comparten un solo motor que solo tiene cargada la IA que se está usando y se cierra solo tras un minuto y medio sin usarse. Lo más que se ocupa ahora es aproximadamente 1,5 GB (al quitar un fondo), y se suelta al terminar. La primera vez que se toca un objeto tras prepararlo puede tardar unos segundos más.
- **El asistente de IA ya maneja Vectorizar:** herramientas `vectorizar` (trae la imagen o una capa de Componer, elige el modo —grabado, corte, silueta, líneas, capas, ilustración, plantillas o relieve—, cambia ajustes, quita colores como el fondo y devuelve cómo ha quedado), `exportar_vectorizado` (el SVG para la láser, o el mapa de relieve y su color para la eufyMake) y `vectorizar_a_componer`. Ya son 30 herramientas.
- Guía: recetas nuevas «Sombras para dar volumen» y «Recortar los bordes de una imagen» (38 recetas).
- Arreglos pequeños de la auditoría: el nombre del proyecto ya no puede colar código en el aviso del 3MF; las miniaturas de trazos con muchísimos puntos ya no pueden fallar en la app de Linux.

## 1.63.1 — 2026-12-06
- **Guía al día:** receta nueva «Agrupar capas en una carpeta» (meter capas en una carpeta con Ctrl+G, desplegarla, cambiarle el nombre, sacar una capa o deshacerla), y las recetas de plantillas explican los **temas** (Navidad, boda, cumpleaños…), que rellenan solos los colores, las letras y el dibujo. El asistente de IA también las encuentra al preguntarle.

## 1.63 — 2026-12-05
- **Relieve automático con IA** (Vectorizar › Relieve › Ajustes, «✨ Calcular la profundidad con IA»): la IA mira la foto, calcula qué está más cerca y qué más lejos, y lo convierte en volumen para el mapa de relieve de la eufyMake. «Cuánto manda la IA» lo mezcla con las alturas de cada zona (a 100, solo la IA). La primera vez descarga el modelo (unos 50 MB, una sola vez). Usa Depth Anything V2 Small (Apache 2.0).
- **Bordes más limpios al quitar el fondo:** las recetas de la Guía «Quitar el fondo de una foto» y «Elegir un objeto tocándolo» incluyen el truco de subir **Limpiar el color del borde** a unos 4 px (pestaña Borde) y comprobarlo con el fondo negro o de color. Y si la IA deja medio transparentes partes claras (botones, brillos), la receta aconseja «Tocar objeto».
- Cuando un asistente de IA quita el fondo o recorta un objeto, ya deja el **color del borde limpio** (4 px) por su cuenta.

## 1.62 — 2026-12-05
- **El asistente de IA ya sabe explicar cómo se hace cada cosa.** Si a Claude o ChatGPT (conectados con «Asistentes») le preguntas «¿cómo quito el fondo de una foto?» o «¿cómo saco el archivo para la láser?», busca la receta en la **Guía** de Krafsti Studio, te la explica con sus pasos y puede **abrírtela en pantalla**, señalando cada botón. Vale también para lo que se hace a mano (Vectorizar, Retocar, dibujo de líneas, pegatina, CMYK…).
- **Sabe dónde estás:** en qué pestaña estás y qué imagen tienes abierta en Retocar o en Vectorizar, para entender «esta imagen» o «lo que tengo puesto». Mirar ya no te cambia de pestaña.
- Al conectarse recibe unas instrucciones más completas: qué hace cada pestaña, que hable claro y paso a paso, que pida los nombres y números escritos, que enseñe la captura antes de exportar y que proponga guardar.

## 1.61 — 2026-12-05
- **Los asistentes de IA (Claude, ChatGPT) ya pueden usar casi todo Krafsti Studio** por la conexión «Asistentes» (MCP): 7 herramientas nuevas y más formatos al exportar.
  - **Plantillas:** ver las que hay y sus campos, crear una pieza (topper, llavero, imán, pin, posavasos, pendientes, adorno) con tema y valores, o varias de una vez con una lista de nombres, y cambiarla después.
  - **Fotos con IA:** quitar el fondo de una imagen y recortar un objeto señalándolo con puntos (la IA mira la captura y dice dónde tocar).
  - **Base para cortar:** la línea de corte alrededor de cualquier diseño, con su agujero (o dos, o ninguno) y su color.
  - **Plancha:** colocar las piezas y sacar la plantilla de colocación.
  - **Exportar para las máquinas:** láser + eufyMake (SVG de corte + PNG, también una pieza por archivo o toda la plancha), STL (+ PNG para la UV) y 3MF de colores.
  - Así se puede pedir, por ejemplo: «recorta el perro de esta foto y hazme un llavero con él, y guárdame los archivos para la láser y la eufyMake».
- Arreglo: al añadir una imagen desde un asistente con un ancho, ya no se descoloca.

## 1.60 — 2026-12-05
- **Tocar objeto** (Retocar › Herramienta, «✨ Tocar objeto»): tocas una persona, un animal o una cosa de la foto y la IA la marca en rosa entera. Si falta un trozo (la cola, un brazo), tócalo también; si sobra algo, Mayúsculas + clic encima. Luego **«Dejar solo lo marcado»** o **«Quitar lo marcado»**. La primera vez descarga el modelo (unos 20 MB, una sola vez); cada imagen la mira una vez (unos segundos) y después cada toque es al momento. Usa SlimSAM (Apache 2.0), una versión ligera de Segment Anything.
- **Letras y dibujos con muestra en las plantillas:** en vez de una lista de nombres, el recuadro de la letra enseña tu texto escrito con esa letra, y al pulsarlo salen todas, cada una con su muestra. Los dibujos salen en una rejilla con su forma de verdad (los del tema, primero).
- Receta nueva en la Guía: «Elegir un objeto tocándolo».

## 1.59 — 2026-12-05
- **Dibujo de líneas con IA** (Retocar › Imagen): pasa una foto o un dibujo a **líneas**, como hecho a lápiz. Dos estilos: **finas** (limpias, con detalle) y **boceto** (trazo suelto). La barra **«Intensidad»** pone más o menos trazo al momento, con o sin fondo blanco, y «Volver a la imagen» lo deshace. Para la láser: «Llevar a Vectorizar», modo Líneas o Grabado. La primera vez descarga el modelo (unos 9 MB por estilo, una sola vez); después tarda unos segundos y funciona sin internet. Usa Informative Drawings (MIT).
- **Estilo pegatina con líneas de IA:** en «Líneas de dentro», «Dibujadas con IA» cambia las rayas entre colores por las líneas de la figura (ojos, pelo, pliegues), como un dibujo a mano.
- **Pieza 3D en colores (.3mf)** para impresoras con varios filamentos (Bambu con AMS, Prusa MMU…), en Exportar › Impresora 3D: la base sale del color de la línea de corte ✂ y encima, una parte por cada color de tus formas, trazos y letras, **en relieve** (sobresalen, 0,6 mm de inicio) o **al ras** (la pieza queda plana). En Bambu Studio cada parte llega ya con su filamento. Las imágenes no entran (para ellas, el PNG de la UV).
- Receta nueva en la Guía: «Foto a dibujo de líneas»; la de la pieza 3D y la de la pegatina, ampliadas.

## 1.58 — 2026-12-05
- **Ampliar con IA.** En Retocar › Imagen y en Vectorizar, debajo del nombre de la imagen: botón **«✨ Ampliar con IA»** con ×2, ×4 o «×4 más nítida». Saca bordes nítidos de logos, dibujos y textos pequeños o borrosos (hasta unos 1000 px de lado), ideal antes de vectorizar. Lo que se haya quitado del fondo sigue quitado. La primera vez pregunta si descarga el modelo, una sola vez (unos 2 MB si ya usaste «Quitar fondo con IA»; si no, unos 17 MB con el motor; el «más nítido», 18 MB más); después funciona sin internet. Usa Real-ESRGAN y va en un hilo aparte, así la ventana no se congela.
- **Estilo pegatina** (Retocar › Imagen): colores planos, contorno oscuro (más grueso por fuera) y **borde blanco** alrededor de la figura, como una pegatina. Barras para los colores, el grosor del contorno y el borde blanco; «Quitar el estilo pegatina» lo deshace. Sin IA y al momento. Va mejor después de «Quitar fondo con IA».
- Recetas nuevas en la Guía: «Ampliar una imagen pequeña con IA» y «Estilo pegatina».

## 1.57 — 2026-12-05
- **Temas en las plantillas.** Cada plantilla tiene arriba un campo **«Tema»**: Navidad, Boda, Cumpleaños, San Valentín, Halloween, Bebé y bautizo, Graduación, Mascotas o Primavera y naturaleza. Al elegirlo se rellenan los colores, las letras, el dibujo y los textos sugeridos («Mr & Mrs», «Happy Halloween»…); después todo se puede cambiar. En el topper, el dibujo del tema hace de «o» o de «&» en la segunda línea (la calabaza en «Halloween», los anillos en «Mr & Mrs»).
- **20 dibujos nuevos**, hechos para cortar (cada uno de una pieza): árbol de Navidad, copo de nieve, regalo, campana, bastón de caramelo, anillos, tarta, corona, calabaza, murciélago, fantasma, luna, sol, nube, mariposa, hoja, huella, hueso, birrete y osito. En la lista salen primero los del tema.
- **Colocar en la plancha** (Exportar › Plancha): eliges la medida de la plancha y coloca todas las piezas en filas, sin pisarse y girando 90° las que caben mejor tumbadas (como los toppers). El lienzo pasa a ser la plancha, y avisa si alguna no cabe.
- **Plantilla de colocación (jig)** para la eufyMake: un SVG con el borde de la plancha y un hueco por pieza (con holgura), para cortarlo en MDF o cartón. Con **«Toda la plancha»** marcado, «Exportar para láser + eufyMake» saca la imagen y el corte del tamaño de la plancha, así cada pieza se imprime en su hueco.
- Receta nueva en la Guía: «Muchas piezas en una plancha (eufyMake)».

## 1.56 — 2026-12-05
- **Vista previa 3D.** Botón nuevo abajo, en Componer: **«Vista previa 3D»**. Enseña cada pieza ✂ con su grosor, lo que se imprime encima con la UV y los cantos (del color de la pieza, de madera o blancos). Las piezas que van una encima de otra salen apiladas, como las letras del topper sobre su base. Arrastra para girar, rueda para acercar, doble clic para volver a la vista inicial. Si no hay línea de corte, se ve la silueta del diseño.
- **«Fondo» con circulitos.** Abajo, «Ver sobre: Cuadros, Blanco, Negro, Color» pasa a **«Fondo»** con un circulito para cada uno (el de color lleva el color elegido), y el botón para elegir el color sigue al lado. También en Retocar.
- Receta nueva en la Guía: «Ver la pieza en 3D antes de cortarla».

## 1.55 — 2026-12-05
- **Tres plantillas nuevas:**
  - **Pin de acrílico** de 25 a 76 mm (1" a 3"): redondo, rectangular o siguiendo el texto, con un dibujo encima. En acrílico transparente, recuerda imprimir una capa de blanco debajo.
  - **Posavasos** redondo, cuadrado o hexagonal, de 100 mm, con una frase, una segunda línea, un dibujo y un borde fino. Para un juego, exporta 4 copias.
  - **Pendientes**: una pareja en espejo (gota, círculo, corazón, hoja o arco iris), con el agujero para la anilla y un dibujo **impreso** con la UV o **calado** (la láser lo corta).
- **Varios nombres de una vez.** En el topper, el llavero, el imán, el pin, el posavasos y el adorno hay un campo **«Varios nombres»**: escribe uno por línea y sale una pieza por nombre, en cuadrícula, cada una en su carpeta. En los toppers, al exportar con «Cada pieza ✂ en su archivo», todas las letras salen en un archivo y todas las bases en otro.
- **Topper: segunda línea en una sola pieza.** Una barrita por debajo une sus letras («is one», «Happy Birthday»), para no pegarlas una a una. Se puede quitar.
- En el llavero y el imán, el dibujo puede ir **encima** del texto.
- La galería de plantillas, en tres columnas. Receta nueva en la Guía: «Varios nombres de una vez».

## 1.54 — 2026-12-05
- **Plantillas.** Nuevo botón **«Plantillas»** arriba de Añadir, en Componer: eliges qué quieres hacer, rellenas un formulario corto (texto, medida, colores) y pulsas «Crear». Las piezas salen ya colocadas, en una carpeta y con la ✂ línea de corte marcada. Para cambiar algo después, elige la carpeta y pulsa **«Editar la plantilla»**.
  - **Cake topper** en dos piezas: las **letras** (el nombre en cursiva y una segunda línea, como «is one») y la **base de color con la estaca** (una o dos, con punta para clavar), con 4 mm de borde alrededor. Se puede cambiar una letra por un **dibujo** (flor, corazón, estrella o globo), y hay colores listos (rosa y blanco, dorado y blanco…). Avisa si las letras salen en varias piezas o si hay trazos demasiado finos para cortar.
  - **Llavero** con nombre y un dibujo, siguiendo el contorno del texto, en círculo o en rectángulo, con el agujero arriba o a la izquierda y **3 mm de material alrededor**.
  - **Imán de nevera**: como el llavero, sin agujero.
  - **Adorno de Navidad**: bola, estrella o árbol, con nombre y año, y agujero para la cinta.
- **Exportar › Láser + eufyMake › «Cada pieza ✂ en su archivo»**: para piezas que van una encima de otra (como el topper), sale un SVG de corte por pieza. Se marca solo cuando hay piezas superpuestas.
- Dos recetas nuevas en la Guía: «Cake topper para una tarta» y «Llavero, imán o adorno con plantilla».

## 1.53 — 2026-12-04
Arreglos pedidos tras usar la 1.52.
- **Carpetas de capas.** Lo que traes con «Importar dibujo vectorial» (SVG, PDF, AI) o con «Llevar a Componer» desde Vectorizar llega en **una sola carpeta** en la lista de capas, con la miniatura del dibujo entero y su nombre, en vez de decenas de capas sueltas.
  - Un clic en la carpeta (o en el dibujo, en el lienzo) lo elige entero: se mueve, se agranda y se gira junto.
  - El **icono de la carpeta** (flecha hacia abajo) la despliega para ver y elegir una capa de dentro; con la flecha hacia arriba se recoge.
  - El ojo y el candado de la carpeta ocultan o bloquean todo lo de dentro. Doble clic: cambiar el nombre.
  - También puedes hacer tus propias carpetas: elige varias capas y pulsa **«Meter en una carpeta»** (Ctrl+G). «Deshacer carpeta» (Ctrl+Mayúsculas+G) las deja sueltas; «Sacar de la carpeta» saca una sola. Arrastrando una capa dentro o fuera de una carpeta desplegada, entra o sale.
- **Arreglado: la app de Linux se quedaba bloqueada** al pulsar «Abrir» con cambios sin guardar. Las preguntas del tipo «¿Seguir de todos modos?» no esperaban la respuesta (y con «Nuevo» el lienzo se borraba aunque pulsaras «Cancelar»). Ahora todas las preguntas de la app son ventanas propias que sí esperan.

## 1.52 — 2026-12-04
- **Vectorizar → Componer, una capa por color.** Nuevo botón «Llevar a Componer (una capa por color)» en Vectorizar: cada color del trazado llega como una capa editable («Color 1 · #HEX»…), para retocar un logo hecho con IA, cambiar un color, quitar un trozo o usar un color como línea de corte.
- **Exportar para impresora 3D.** En Exportar de Componer, sección «Impresora 3D»: la pieza (su línea de corte ✂, con los agujeros) sale como **.stl** con el grosor que elijas, a su medida real en milímetros, lista para Bambu Studio, Cura o PrusaSlicer. Si quieres, también sale el **PNG del mismo tamaño** para imprimir el color encima con la UV.
- Dos recetas nuevas en la Guía: «Separar un dibujo en capas» y «Pieza para impresora 3D».

## 1.51 — 2026-12-04
Mejoras pedidas al usarla con las máquinas.
- **Pegar imágenes**, también en la aplicación de Linux (antes no pegaba nada): botón **«Pegar imagen»** en Componer, Vectorizar y Retocar, y Ctrl+V. Vale una imagen copiada del navegador («Copiar imagen»), una captura de pantalla, archivos de imagen copiados en la carpeta o la dirección de una imagen de internet.
- **Corte sugerido:** si falta la línea de corte al pulsar «Exportar para láser + eufyMake», la app pregunta cuál de tus trazos o formas es el contorno de la pieza y lo marca como ✂.
- **Sangrado con los colores del dibujo:** los colores del borde del dibujo se estiran un poco por fuera del corte; si la impresión queda un pelín movida, no se ve la madera. Casilla en Exportar (marcada de inicio).
- **Botones ↺** junto a cada barra: aparecen cuando cambias un ajuste y lo devuelven a su valor de inicio con un clic.
- **Enviar comentario:** al final de la Guía (o pulsando la etiqueta de la versión). Abre GitHub con el texto, la versión y el sistema ya escritos; si no tienes cuenta, «Copiar el texto» para mandarlo por WhatsApp o correo.
- Los asistentes de IA (MCP) ya pueden marcar una forma o un trazo como línea de corte.

## 1.50 — 2026-11-30
- **Ventanas pequeñas.** Con menos de 1180 px de ancho (por ejemplo, Windows con el zoom al 125 % en un portátil de 1366 px), la lista de capas ya no se va abajo dejando el lienzo en una franja: siguen las tres columnas, más estrechas, en Componer y en Vectorizar.
- La cabecera queda en una sola línea: a ese ancho, Nuevo, Abrir y Asistentes muestran solo su icono (y por debajo de 1000 px, también Guardar y Guía). Al pasar el ratón por encima dicen qué hacen.
- La barra de herramientas de Componer (Mover, Pluma, Varita…) también pasa a iconos para no ocupar dos líneas.
- Probado en Chrome a 1366, 1180, 1093, 960 y 880 px, y en la aplicación de Linux a 1093 y 960 px.

## 1.49 — 2026-11-30
Versión de pulido, tras un recorrido completo por la herramienta pensando en quien la abre por primera vez.
- **Guardar es tu proyecto; Exportar, lo que sale para las máquinas.** Todos los botones que sacan archivos dicen ahora «Exportar…» (SVG, PNG, PDF para imprenta, láser + eufyMake, «Exportar todos…» en Convertir).
- **La primera vez, la guía se abre sola** con la bienvenida, y el lienzo vacío tiene un botón «¿Primera vez? Abre la Guía».
- **Exportar en Componer**, en un orden más útil: primero láser + eufyMake y el SVG para la láser, luego la imagen (PNG o JPG) y al final el PDF para imprenta.
- **Fuera los repetidos:** «Guardar el trabajo» y «Abrir un trabajo» de Vectorizar (ya están arriba), los Deshacer y Rehacer de dentro de Retocar (están las flechas de arriba) y el segundo botón «Pluma» (queda el de la barra; «Fondo» pasa a la fila de formas).
- **Nuevo** también funciona en Vectorizar (empieza con otra imagen).
- **Ctrl+S y Ctrl+O** hacen lo mismo que Guardar y Abrir también en Retocar.
- Al traer la primera imagen, el aviso dice su tamaño también en centímetros.
- Retocar: el aviso de pantalla vacía empieza por la IA; las pestañas quedan en 3 + 2 sin hueco.
- Abrir y Guardar se ponen al día en cuanto cambias de pestaña; «Copiar código SVG», más discreto.

## 1.48 — 2026-11-30
- **Nuevo · Abrir · Guardar en la cabecera**, siempre a mano y en cualquier pestaña. **Guardar** 💾 (Ctrl+S) guarda el proyecto (la primera vez pregunta dónde) y dice «Guardado ✓»; un **puntito rojo** avisa de cambios sin guardar. En Vectorizar guarda el trabajo de Vectorizar y en Retocar, la imagen retocada.
- Las **flechitas** junto a Abrir y Guardar tienen el resto: el nombre del proyecto, guardar en una carpeta, como archivo o como paquete .zip, y abrir un archivo o una carpeta.
- La pestaña **«Guardar» del panel pasa a llamarse «Exportar»** (en Componer y en Retocar): ahí queda solo lo que sacas para las máquinas (PNG/JPG, SVG, láser + eufyMake, PDF para imprenta).
- Las pestañas del panel van en **dos filas**, menos apretadas.
- **Deshacer y Rehacer** solo con su flecha, para ahorrar sitio.
- La guía, al día con estos cambios.

## 1.47 — 2026-11-29
- **Guía renovada.** Al abrirla, una **bienvenida** cuenta qué es Krafsti Studio y qué se puede hacer con ella (láser, impresoras UV como la eufyMake, fotos e imprenta), y debajo están las recetas.
- **23 recetas** (antes 12). Nuevas: *Plantillas para pintar con spray*, *Relieve para la eufyMake*, *Afinar el borde de un recorte*, *Traer un dibujo de Illustrator, SVG o PDF*, *Dibujar con la pluma*, *Convertir una imagen en trazo (y al revés)*, *Mover varias capas juntas*, *Recortar una capa con otra (máscara)*, *Mezclar capas y poner un fondo*, *Preparar para imprenta (CMYK)* y *Conectar con un asistente de IA*.
- Puestas al día: *Primeros pasos* (las pestañas en su orden actual), *Diseñar sobre una pieza escaneada* (borde suave del recorte) y *Guardar el trabajo* (paquete .zip).
- Si el botón de un paso todavía no está a la vista, la guía dice qué hay que hacer antes para que aparezca (por ejemplo, «elige primero una imagen en la lista de capas»).

## 1.46 — 2026-11-29
- **El borde de una máscara se aplica a lo que recorta.** Si a la forma o el trazo que hace de máscara («Recorta todas las capas de debajo» o «Recorta solo la capa de debajo») le pones «Comer hacia dentro», «Difuminar» o un desenfoque, lo recortado sale con ese mismo borde (suave, comido o desenfocado). Sin efectos, recorta con el borde exacto, como antes. Funciona en pantalla, al guardar PNG/JPG, en el PDF CMYK y en «Guardar para láser + eufyMake». En el SVG la máscara sigue como recorte con borde duro (avisa).

## 1.45 — 2026-11-29
- **Capas encadenadas: «Ajustar solo esta (un momento)»**, en medio de los otros dos botones. Mientras está encendido (parpadea), la capa elegida se mueve, agranda y gira sola, sin las demás de su cadena, y sin desencadenarla. Al volver a pulsarlo deja de parpadear y vuelven a ir juntas como estaba puesto. No se guarda con el proyecto.
- Arreglado: después de pulsar uno de los botones de la cadena, las flechas del teclado cambiaban de botón en vez de mover la capa.

## 1.44 — 2026-11-29
- **Capas encadenadas: «Solo mover juntas»** (Componer › Capa, debajo de «Encadenada con…»). Cada cadena tiene su ajuste:
  - **Mover, agrandar y girar juntas** (como hasta ahora, el de inicio): al tirar de una esquina o girar, cambian todas.
  - **Solo mover juntas**: siguen moviéndose juntas, pero al agrandar o girar cambia solo la capa que tocas. Así se ajusta un título sin desencadenarlo.
  - Si eliges varias capas a mano (Ctrl+clic), se agrandan y giran juntas igualmente.

## 1.43.1 — 2026-11-29
- **Arreglado: al pulsar «Perceptual» (o cualquier botón de opciones de abajo del panel) la ventana entera se iba hacia arriba y no se podía volver.** Cada botón de opciones lleva dentro una casilla invisible que estaba colocada fuera de su sitio; al pulsarlo, el programa desplazaba toda la ventana hacia ella. Ahora va dentro de su botón y, además, si algo moviera la ventana entera, se devuelve sola a su sitio.

## 1.43 — 2026-11-29
- **Para imprenta (CMYK)** (Componer › Guardar):
  - **Guardar PDF CMYK**: el diseño a la **medida real** del lienzo, en tinta CMYK y con el **perfil de color dentro** (como «intención de salida», que es lo que miran las imprentas). Se pinta a la resolución del lienzo y, si tiene menos de 300 ppp, a 300 (letras y formas nítidas). Lo transparente queda como papel, sin tinta.
  - **Perfiles**: GRACoL 2013 (papel estucado, el de las imprentas de EE. UU.; el de inicio), GRACoL 2013 sin estucar y SWOP 2013 (revistas). Con **«Cargar el perfil de mi imprenta (.icc)…»** se usa el de tu imprenta; se queda guardado en el ordenador. Los perfiles europeos de la ECI no se pueden repartir: se bajan gratis de eci.org y se cargan así.
  - **Relativo o Perceptual**: cómo pasar los colores que la tinta no alcanza (Relativo, el recomendado; Perceptual, para fotos muy vivas).
  - **Ver cómo saldrá impreso**: enseña encima del lienzo cómo quedarán los colores en papel; manteniendo pulsado un botón se ve el original, y se puede marcar en rosa lo que cambia mucho (los azules y verdes muy vivos de pantalla suelen apagarse).
  - El motor de color (**Little CMS**) y el perfil se descargan **una sola vez** (unos 4 MB, pregunta antes); después funciona sin internet.
- Para la eufyMake no cambia nada: sigue con el PNG (RGB).

## 1.42 — 2026-11-29
- **Retocar › Pintar** (pestaña nueva): herramientas para arreglar la foto a mano, no solo para quitar el fondo.
  - **Pincel** con color, tamaño, dureza (de borde limpio a difuso) y opacidad; **Lápiz** píxel a píxel, sin suavizar, como el de Paint.
  - **Dedo**: arrastra el color como en pintura fresca. **Desenfocar**: suaviza solo por donde pasas.
  - **Tampón de clonar**: Alt+clic (o «Elegir de dónde copiar») en un sitio bueno y pinta encima de lo que quieras tapar; una cruz rosa dice de dónde copia. «Alineado» sigue copiando de donde iba al volver a pintar.
  - **Bote de pintura**: rellena la zona pegada de color parecido (o ese color en toda la imagen), con tolerancia.
  - **Tomar color**: Alt+clic con el pincel, el lápiz o el bote, o el botón «Tomar color de la imagen».
  - Mayúsculas+clic traza una línea recta desde el último punto; las teclas [ y ] cambian el tamaño; con una **tableta gráfica**, la presión cambia el grosor.
  - Lo que se pinta con color, se clona o se rellena **se ve aunque estuviera quitado**.
- **Zona de trabajo** (en Herramienta y en Pintar): «Marcar zona con el lazo» y rodear; los pinceles (también el de quitar y devolver) y el bote **solo actúan dentro** (rayas rosas). Para no pasarse en sitios delicados.
- **Deshacer** también recupera lo pintado (paso a paso). La vista **«Original»** enseña la foto sin pintar.
- Guía nueva: «Arreglar una foto pintando».

## 1.41.1 — 2026-11-29
- **Arreglado: «Difuminar», el desenfoque y la sombra interna no hacían nada en la app de Linux** (también el borde suave de las selecciones). La app de escritorio de Linux usa WebKit, que no hace caso del desenfoque de los lienzos y lo ignora sin avisar. Ahora Krafsti comprueba al arrancar si el navegador sabe desenfocar y, si no, lo hace él mismo (gaussiano aproximado con tres pasadas de caja; da casi lo mismo que el de Chrome). En Windows y en el navegador no cambia nada.

## 1.41 — 2026-11-29
- **Pieza escaneada** (Componer › Añadir › «Pieza para cortar»): abres el escaneo de una pieza ya cortada (PDF del escáner, JPG o PNG) y Krafsti:
  - lee la **medida real** del propio archivo (los ppp del escáner; si una imagen no los trae, los pregunta);
  - saca la **silueta** con la IA de quitar fondos, en dos pasadas (primero busca la pieza en la hoja y luego afina el borde), sin la sombra que deja el escáner con la tapa abierta; los **agujeros de verdad** se respetan;
  - ajusta el lienzo a la pieza (con 5 mm de margen) y crea arriba el **Recorte maestro** (✂, también es la línea de corte) y debajo el **escaneo como referencia** (bloqueado y medio transparente; no se imprime ni se guarda).
- **Máscaras** (Componer › Capa, en formas y trazos): **«Recorta todas las capas de debajo» (recorte maestro)** o **«Recorta solo la capa de debajo»**. La máscara no se pinta: se ve su contorno a rayas rosas. **Margen hacia dentro** (mm) para que lo impreso quede un poco dentro del borde. Funciona en pantalla, al guardar PNG/JPG, en «Guardar para láser + eufyMake» (con el sangrado) y en el SVG (como recorte).
- Guía nueva: «Diseñar sobre una pieza escaneada».

## 1.40.1 — 2026-11-29
- Arriba del panel de Componer se ve siempre **qué capa está elegida** («Capa elegida: … · imagen»), o cuántas.
- **Aviso** cuando se pone un modo de fusión a una capa que no tiene nada debajo (no cambiaría nada): seguramente se quería otra capa. Pasó al cambiar el color de unos ojos: la fusión acabó en la cara, que está debajo de todo.
- **Aviso** en «Borde» cuando la imagen llena todo el lienzo sin transparencias («Comer» y «Difuminar» apenas se notarían).

## 1.40 — 2026-11-29
- **Las capas encadenadas (o elegidas juntas) se escalan y se giran a la vez**: al tirar de una esquina o del tirador de girar de una de ellas, las demás cambian igual, manteniendo distancias y proporciones, como un grupo de Illustrator.
- **Suavizar puntos** (trazos, panel Capa): redondea el trazo pasando por sus puntos, con un deslizador de «cuánto». Un cuadrado de 4 puntos se vuelve casi un círculo. «Esquinas rectas» hace lo contrario. Con la pluma y un punto elegido, solo ese punto.
- **Convertir en trazo** (imágenes, panel Capa): **Silueta**, el contorno de lo que no es transparente (ideal después de quitar el fondo), o **Por colores**, un trazo por cada color, encadenados. Quedan editables con la pluma, se pueden suavizar, unir o usar como línea de corte.
- **Convertir en imagen** (textos, formas y trazos): los pasa a píxeles para retocarlos.
- **Guardar como paquete (.zip)** (Componer › Guardar): todo el proyecto con sus imágenes en un solo archivo, para mandarlo por email; lleva también una vista pequeña (`vista.png`). Se abre con «Abrir archivo…» o arrastrándolo, sin descomprimir.

## 1.39 — 2026-11-28
- **Base alrededor** (Componer › Añadir › «Pieza para cortar»): crea detrás del texto y los dibujos una pieza de borde redondeado que los rodea, como un letrero de puerta o una pegatina. Se elige la distancia, lo liso que queda (rellena los huecos entre letras), el color y **uno o dos agujeros** para colgarla (en una pestañita arriba, sin comerse el dibujo). Es la **línea de corte** (✂). Si se pulsa otra vez, la rehace.
- **✂ Línea de corte** (Componer › Capa): cualquier forma o trazo puede marcarse como línea de corte; por ejemplo, la silueta de unos aretes.
- **Guardar para láser + eufyMake** (Componer › Guardar): un mismo diseño, dos archivos que coinciden al milímetro:
  - `…_corte.svg`: solo la línea de corte, roja y fina, a medida real, para **LightBurn**.
  - `…_impresion.png`: el dibujo en color con su resolución dentro, para **eufyMake Studio**.
  - **Sangrado** (0,5 mm de inicio): el color se alarga un poco por fuera del corte, para que no quede madera sin pintar si la pieza queda un poco movida.
  - **Copias**: varias piezas iguales en una hoja (por ejemplo, 6 pares de aretes), con la misma cuadrícula en los dos archivos.
- **Importar dibujo vectorial (SVG, PDF y AI)**: los dibujos entran como **formas editables**, cada figura en su capa (encadenadas), con sus colores y a su **medida real**. También al arrastrarlos a Componer. Los .ai tienen que estar guardados «compatibles con PDF» (lo normal); los antiguos avisan de cómo guardarlos. Para PDF y AI se descarga una sola vez el lector de PDF (pdf.js, 1,4 MB). Los textos que no estén pasados a contornos, las imágenes de dentro y las máscaras de transparencia no se traen (avisa); los degradados entran con su primer color.
- Guía nueva: «Letrero o pieza para cortar e imprimir».

## 1.38 — 2026-11-28
- **Quitar fondo con IA** (Retocar › Herramienta): reconoce la figura principal (persona, animal, objeto o dibujo) y quita lo demás, también con fondos de varios colores o con detalles finos como el pelo. Funciona **dentro del propio ordenador**, sin mandar la imagen a ningún sitio.
  - **La primera vez** pregunta y descarga el modelo de IA (unos 100 MB, con barra de progreso). Queda guardado: **no se vuelve a descargar**, ni siquiera al actualizar la aplicación, y desde entonces funciona sin internet.
  - Tarda unos segundos; mientras piensa, la ventana sigue respondiendo.
  - Es un paso de deshacer, y después se repasa con lo de siempre: «Limpiar el color del borde», suavizar, pincel o lazo.
  - El modelo es **IS-Net** (licencia Apache 2.0: lo que hagas con él se puede vender).
- La guía «Quitar el fondo de una foto» empieza ahora por la IA.

## 1.37 — 2026-11-28
- **Retocar, con más control en los contornos:**
  - **Limpiar el color del borde** (pestaña Borde): los píxeles del contorno toman el color de dentro; quita filos blancos o restos del fondo anterior, por ejemplo en las puntas del pelo.
  - **Suavizar el contorno:** redondea escalones y quita picos y pelillos sueltos sin mover el borde.
  - **Rango de color** (herramienta nueva): tocas un color y se marcan en rosa todos los parecidos de la imagen (Mayúsculas+clic añade más); «Parecido» y «Suavidad»; luego «Quitar estos colores» o «Dejar solo estos colores».
  - **Lazo** (herramienta nueva): rodea una zona arrastrando, o punto a punto con clics, y se quita o se devuelve lo de dentro (o lo de fuera).
  - **Pincel con dureza:** con menos dureza es blando y quita o devuelve poco a poco hacia el borde.
  - **Vista «Máscara»:** blanco lo que queda, negro lo quitado, para cazar restos y agujeros.

## 1.36 — 2026-11-27
- **Empieza en Componer**, y las pestañas van en este orden: Componer, Vectorizar, Retocar, Convertir («Convertir formato» pasa a «Convertir»).
- **Fusión de capas:** en la pestaña Imagen, nuevo apartado «Fusión» con los 27 modos de Photoshop (Multiplicar, Trama, Superponer, Luz suave, Color, Tono, Saturación, Luminosidad, Diferencia, Restar, Dividir, Disolver…), en castellano y con su nombre en inglés, y ◀ ▶ para probarlos uno tras otro. Vale para cualquier capa y se mezcla con todo lo de debajo. Sale igual en el PNG y el JPG; en el SVG van los que el SVG entiende.
- **Quitar selección:** botón en la barra de arriba (solo aparece cuando hay una selección) y también con Esc.
- **Fondo:** botón en Añadir que crea una capa «Fondo» de color o degradado, que llena el lienzo (rectangular o redondo), va detrás de todo y sigue al lienzo si cambia de tamaño.
- Asistentes: `cambiar_capa` acepta `modo_fusion` y hay una herramienta nueva, `anadir_fondo`.

## 1.35 — 2026-11-26
- **El PNG y el JPG llevan dentro su resolución** (300 ppp, o la que tenga el lienzo): eufyMake Studio, LightBurn y demás los abren a su tamaño real. Antes suponían 72 o 96 ppp y un llavero de 50 mm salía de unos 21 cm.
- **La ventana «Asistentes» explica paso a paso cómo añadir Krafsti Studio en la aplicación de ChatGPT** (vale la cuenta gratuita; se usa desde el modo Work), y recuerda revisar números y nombres antes de imprimir.

## 1.34.2 — 2026-11-26
- **Otro arreglo para ChatGPT de escritorio:** su intermediario pone en la respuesta la etiqueta «chunked» pero la manda entera, sin trocear. El puente ya no se fía de la etiqueta: se queda con la forma que dé una respuesta completa.

## 1.34.1 — 2026-11-26
- **Arreglo de la conexión con asistentes desde ChatGPT de escritorio (Windows):** ChatGPT pasa las conexiones por un intermediario que entrega las respuestas «por trozos» (chunked), y el puente `--mcp` no las entendía («Respuesta extraña de Krafsti Studio (código 200)»). Ahora las entiende, y si algo no cuadra el aviso enseña lo que llegó.

## 1.34 — 2026-11-25
- **«Guardar»** en lugar de «Descargar»: en la aplicación, y en Chrome y Edge, sale la ventana «Guardar como» para elegir dónde. «Guardar todos» (Convertir formato) pide una carpeta una sola vez.
- **Carpetas sin avisos en la aplicación**: guardar en una carpeta, abrir carpeta, guardar y abrir usan las ventanas del sistema y ya no preguntan «Allow this site…». Recuerda la última carpeta. En Linux, las carpetas ahora también funcionan.
- **Arreglo**: «Abrir archivo…» con un proyecto guardado en carpeta ya no lo abre con las imágenes vacías: en la aplicación las lee de `imagenes/` (y la carpeta queda vinculada); en el navegador avisa de que se abre con «Abrir carpeta…».
- **Vectorizar guarda el trabajo**: «Guardar el trabajo…» y «Abrir un trabajo…» (Ctrl+S / Ctrl+O) guardan la imagen con sus ajustes, colores protegidos, grupos, tonos incluidos, láminas y alturas.
- **Conectar con asistentes (MCP)**, en la aplicación: botón «Asistentes» para que Claude Desktop o ChatGPT de escritorio manejen Componer (textos, formas, imágenes, unir y restar, texto alrededor del círculo, exportar, guardar, captura). Apagado de inicio y solo en el propio ordenador.

## 1.33 — 2026-11-25
- **Aplicación de escritorio para Windows y Linux**, que avisa sola cuando hay una versión nueva. Dentro de la aplicación, guardar abre la ventana «Guardar como» del sistema.
- Icono nuevo: la K hecha de tres piezas. Ahora también sale en la pestaña del navegador.

## 1.32 — 2026-11-25
- Limpieza por dentro, sin cambios al usarla. Se suman pruebas automáticas (`pruebas/pruebas_krafsti.py`).

## 1.31 — 2026-11-25
- Funciona **sin internet**: las fuentes y el motor de Vectorizar van dentro del archivo.
- El SVG saca las letras **tal como se ven**, también las escritas a mano.
- **Guía** dentro de la aplicación: 9 recetas paso a paso que señalan los botones.
- Duplicar varias capas a la vez.

## 1.30 — 2026-11-24
- Guardar cualquier capa como **trazado**.
- **Color tomado** a la vista y **paleta de colores** del proyecto.
- Al tirar de una esquina, las formas crecen **sin deformarse** (con Mayúsculas, sí se deforman).
- **Desenfoque**: normal, de movimiento y radial.

## 1.29 — 2026-11-24
- **Iconos** en las herramientas.
- **Texto que sigue una línea**: sobre un trazado, una forma o un círculo, con «Darle la vuelta» para la parte de abajo.

## 1.28 — 2026-11-24
- **Unir y restar formas**: unir, restar, solo lo que se cruza, quitar lo que se cruza. Sirve para hacer el agujero de un llavero o unir un texto a su marco.
- «Convertir en forma» para textos (letras unidas) e imágenes (su silueta).

## Antes (V8 a V27, noviembre de 2026)
- **V8–V13**: Vectorizador Láser: modos de grabado, corte, silueta, líneas, capas, ilustración, plantillas de estarcido, mapa de relieve para la eufyMake, «Quitar fondo» y el primer editor de capas.
- **V14–V18**: nombre Krafsti Studio. Formas, pluma, selecciones, SVG directo desde Componer, unidades, reglas, guías e imanes.
- **V19–V22**: guardar proyectos y copia automática; aspecto de aplicación; lienzo circular y textos alrededor del círculo.
- **V23–V27**: varias capas, varita, borde y color de la capa, tomar color, pluma como «pad», ajustes de imagen, trazados, sombras y botón Nuevo.
