# Motor de cálculo del Bosquejo 3D

| Archivo | Qué es | Licencia |
|---|---|---|
| `planegcs.wasm` | **planegcs**, el motor de bosquejo de **FreeCAD** (https://github.com/FreeCAD/FreeCAD), en la versión para navegador **@salusoft89/planegcs 1.3.0** (https://github.com/Salusoft89/planegcs), sin cambios. | LGPL 2.0 o posterior (`LICENSE-planegcs.txt`) |
| `motor.js` | Las pocas líneas que lo ponen en marcha. | La de Krafsti Studio |
| `poner_motor.py` | Lo mete en `index.html`, entre `<!-- MOTOR planegcs -->` y `<!-- /MOTOR -->`. | La de Krafsti Studio |

Va dentro de `index.html` para que el Bosquejo 3D funcione **sin internet** y abriendo el archivo con doble clic. Se puede cambiar por otra versión con `poner_motor.py`.
