# Archivos de IA de Krafsti Studio

Krafsti Studio los descarga **una sola vez**, la primera vez que se usa «Quitar fondo con IA» o «Ampliar con IA», y los guarda en el propio ordenador. Después funciona sin internet. Cada IA baja solo lo que le falta (el motor es el mismo para las dos).

| Archivo | Qué es | Licencia |
|---|---|---|
| `isnet-krafsti.onnx` | Modelo **IS-Net general-use** (Xuebin Qin et al., «Highly Accurate Dichotomous Image Segmentation», ECCV 2022, https://github.com/xuebinqin/DIS), en ONNX (exportación del proyecto rembg). Krafsti lo guarda con los pesos en media precisión (float16, que se pasan a float32 al cargar) y solo con la salida principal; el resultado es el mismo. | Apache 2.0 |
| `realesr-animevideov3-x4.onnx` | Modelo **Real-ESRGAN animevideov3** (`SRVGGNetCompact`, Xintao Wang et al., https://github.com/xinntao/Real-ESRGAN), el de «Ampliar con IA» ×2 y ×4 (rápido, 2,5 MB). Pasado a ONNX por Krafsti a mano (opset 17, float32) desde `realesr-animevideov3.pth` de la versión v0.2.5.0, sin cambiar los pesos. | BSD-3-Clause |
| `realesrgan-anime-x4.onnx` | Modelo **Real-ESRGAN x4plus anime 6B** (Xintao Wang et al., https://github.com/xinntao/Real-ESRGAN), para «Ampliar con IA» («×4 más nítida»). Krafsti lo pasó a ONNX a mano (`RRDBNet`, 6 bloques, opset 17, float32) desde el `RealESRGAN_x4plus_anime_6B.pth` de la versión v0.2.2.4, sin cambiar los pesos. | BSD-3-Clause |
| `lineas-estilo1.onnx` | Modelo **Informative Drawings** (Caroline Chan, Frédo Durand y Phillip Isola, «Learning to generate line drawings that convey geometry and semantics», CVPR 2022, https://github.com/carolineec/informative-drawings), el de «Dibujo de líneas con IA», estilo fino. Pesos `model.pth` del espacio de Hugging Face `carolineec/informativedrawings` (la conversión a ONNX de `rocca/informative-drawings-line-art-onnx` tiene exactamente esos pesos); Krafsti guarda los pesos en media precisión (float16, se pasan a float32 al cargar). | MIT |
| `lineas-estilo2.onnx` | El mismo modelo con los pesos del estilo 2 (`model2.pth`, trazo de boceto), para «Dibujo de líneas con IA» › Boceto. Mismo formato. | MIT |
| `sam-encoder.onnx` y `sam-decoder.onnx` | Modelo **SlimSAM-77** (Zigeng Chen, Gongfan Fang, Xinyin Ma y Xinchao Wang, «0.1% Data Makes Segment Anything Slim», NeurIPS 2024, https://github.com/czg1225/SlimSAM; derivado de **Segment Anything** de Meta AI, Apache 2.0), el de «Tocar objeto» en Retocar. Exportación ONNX de Xenova (`Xenova/slimsam-77-uniform`, transformers.js): codificador de imagen y decodificador de puntos; Krafsti guarda los pesos en media precisión (float16, se pasan a float32 al cargar). | Apache 2.0 |
| `ort.wasm.min.js`, `ort-wasm-simd-threaded.mjs`, `ort-wasm-simd-threaded.wasm` | **ONNX Runtime Web** 1.31.1 (Microsoft), el motor que ejecuta el modelo dentro de la página. | MIT |

Más detalles en `AVISOS-TERCEROS.md`.
