# Archivos de IA de Krafsti Studio

Krafsti Studio los descarga **una sola vez**, la primera vez que se usa «Quitar fondo con IA» (Retocar), y los guarda en el propio ordenador. Después funciona sin internet.

| Archivo | Qué es | Licencia |
|---|---|---|
| `isnet-krafsti.onnx` | Modelo **IS-Net general-use** (Xuebin Qin et al., «Highly Accurate Dichotomous Image Segmentation», ECCV 2022, https://github.com/xuebinqin/DIS), en ONNX (exportación del proyecto rembg). Krafsti lo guarda con los pesos en media precisión (float16, que se pasan a float32 al cargar) y solo con la salida principal; el resultado es el mismo. | Apache 2.0 |
| `ort.wasm.min.js`, `ort-wasm-simd-threaded.mjs`, `ort-wasm-simd-threaded.wasm` | **ONNX Runtime Web** 1.31.1 (Microsoft), el motor que ejecuta el modelo dentro de la página. | MIT |

Más detalles en `AVISOS-TERCEROS.md`.
