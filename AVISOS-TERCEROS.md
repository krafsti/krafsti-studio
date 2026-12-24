# Avisos de terceros (Third-party notices)

Krafsti Studio lleva dentro estos componentes, cada uno con su licencia. *Krafsti Studio includes the following third-party components, each under its own license.*

## Librerías

- **ImageTracerJS 1.2.6** — András Jankovics (https://github.com/jankovicsandras/imagetracerjs). Dominio público: *The Unlicense* (texto abajo).
- **Clipper 6.4.2** (Javascript 6.4.2.2) — Copyright Angus Johnson 2010-2017; port a JavaScript de Timo (http://www.angusj.com). *Boost Software License 1.0* (texto abajo).
- **earcut 2.2.4** (desde la 1.52; triangula las caras de la pieza 3D) — Copyright (c) 2016, Mapbox (https://github.com/mapbox/earcut). *ISC License* (texto abajo).

## En la aplicación de escritorio (desde la 1.51)

- **arboard** (leer el portapapeles para pegar imágenes) — 1Password y colaboradores (https://github.com/1Password/arboard). *MIT o Apache License 2.0*, a elegir.
- **png** (guardar como PNG la imagen pegada) — The image-rs Developers (https://github.com/image-rs/image-png). *MIT o Apache License 2.0*.
- **ureq** (descargar la imagen de una dirección copiada) — Martin Algesten y colaboradores (https://github.com/algesten/ureq). *MIT o Apache License 2.0*.
- **tauri-plugin-opener** (abrir la página de comentarios en el navegador) — Tauri Programme within The Commons Conservancy (https://github.com/tauri-apps/plugins-workspace). *MIT o Apache License 2.0*.

## Se descargan aparte, una sola vez (no van dentro del archivo)

- **IS-Net, modelo «general use»** — Xuebin Qin, Hang Dai, Xiaobin Hu, Deng-Ping Fan, Ling Shao y Luc Van Gool, «Highly Accurate Dichotomous Image Segmentation» (ECCV 2022), https://github.com/xuebinqin/DIS. *Apache License 2.0* (texto abajo). Exportación a ONNX del proyecto rembg (Daniel Gatis, https://github.com/danielgatis/rembg, licencia MIT). Modificado por Krafsti: pesos guardados en media precisión (float16, que se pasan a float32 al cargar) y solo la salida principal.
- **planegcs**, el motor de bosquejo de FreeCAD, en el paquete **@salusoft89/planegcs 1.3.0** (desde la 1.79; calcula las medidas del Bosquejo 3D) — los autores de FreeCAD y Salusoft89 (https://github.com/Salusoft89/planegcs). *LGPL 2.0 o posterior* (texto en `bosquejo/LICENSE-planegcs.txt`). Va sin cambios dentro de `index.html`, en un bloque marcado que se puede sustituir (cómo, en `bosquejo/LEEME.md`).
- **libheif 1.23.7** con **libde265**, en el paquete **libheif-js** (desde la 1.72; se descarga una vez, desde la carpeta `heic/`, al abrir una foto HEIC) — struktur AG, Dirk Farin y colaboradores (https://github.com/strukturag/libheif). *LGPL 3.0* (texto en `heic/LICENSE-libheif.txt`). Va sin cambios, en archivos aparte que se pueden sustituir.
- **ezdxf** (desde la 1.73) — Manfred Moitzi (https://github.com/mozman/ezdxf). *MIT*. Solo se usa el archivo DXF vacío que genera, como plantilla para escribir los DXF; su código no va en la app.
- **PSD** (desde la 1.75) — lector y escritor propios, hechos con la especificación pública de Adobe. En `pruebas/`, `formas.psd` y `mesas.psd` vienen de psd-tools (https://github.com/psd-tools/psd-tools), *MIT*; no van en la app.
- **pdf.js 3.11.174** (desde la 1.39; se descarga una vez, desde la carpeta `pdf/`, al importar un PDF o un .ai) — Mozilla Foundation (https://github.com/mozilla/pdf.js). *Apache License 2.0* (texto abajo).
- **Little CMS 2.16** (desde la 1.43; se descarga una vez, desde la carpeta `color/`, al guardar en CMYK o ver cómo saldrá impreso) — Marti Maria Saguer (https://github.com/mm2/Little-CMS), compilado para el navegador por **lcms-wasm 1.0.5** — Matt DesLauriers (https://github.com/mattdesl/lcms-wasm). *MIT* (textos en `color/LICENSE-littlecms.txt` y `color/LICENSE-lcms-wasm.md`).
- **Perfiles de color GRACoL 2013, GRACoL 2013 sin estucar y SWOP 2013** (desde la 1.43; carpeta `color/`) — Copyright X-Rite, Inc., publicados por Idealliance: «may be used, embedded, exchanged, included in commercial software and shared without restriction. It may not be altered without written permission of IDEAlliance except for single site use.» Se reparten sin cambios.
- **Real-ESRGAN** (desde la 1.58; «Ampliar con IA», carpeta `ia/`): modelos *realesr-animevideov3* (×4, «rápida») y *RealESRGAN_x4plus_anime_6B* (×4, «más nítida») — Copyright (c) 2021, Xintao Wang (https://github.com/xinntao/Real-ESRGAN). *BSD 3-Clause License* (texto abajo). Pasados a ONNX por Krafsti sin cambiar los pesos.
- **Informative Drawings** (desde la 1.59; «Dibujo de líneas con IA», carpeta `ia/`): modelos de los estilos 1 y 2 — Copyright (c) 2022 Caroline Chan (https://github.com/carolineec/informative-drawings). *MIT License* (texto abajo, con su aviso). Pesos pasados a media precisión por Krafsti.
- **SlimSAM-77** (desde la 1.60; «Tocar objeto» en Retocar, carpeta `ia/`) — Zigeng Chen, Gongfan Fang, Xinyin Ma y Xinchao Wang (https://github.com/czg1225/SlimSAM), a partir de **Segment Anything** — Copyright (c) Meta Platforms, Inc. and affiliates (https://github.com/facebookresearch/segment-anything). *Apache License 2.0* (texto abajo). Exportación ONNX de Xenova (https://huggingface.co/Xenova/slimsam-77-uniform); pesos pasados a media precisión por Krafsti.
- **Depth Anything V2 Small** (desde la 1.63; «Volumen automático con IA» en Vectorizar › Relieve, carpeta `ia/`) — Lihe Yang, Bingyi Kang, Zilong Huang, Zhen Zhao, Xiaogang Xu, Jiashi Feng y Hengshuang Zhao (https://github.com/DepthAnything/Depth-Anything-V2). El modelo Small se publica con *Apache License 2.0* (texto abajo). Exportación ONNX de onnx-community (https://huggingface.co/onnx-community/depth-anything-v2-small); pesos pasados a media precisión por Krafsti.
- **ONNX Runtime Web 1.31.1** — Copyright (c) Microsoft Corporation (https://github.com/microsoft/onnxruntime). *MIT License* (texto abajo).

## Fuentes (Google Fonts, vía Fontsource, subconjunto latino, en woff2 dentro del archivo)

- **Bebas Neue** — Copyright 2019 The Bebas Neue Project Authors (https://github.com/dharmatype/Bebas-Neue). SIL Open Font License 1.1 (texto abajo).
- **Anton** — Copyright 2020 The Anton Project Authors (https://github.com/googlefonts/AntonFont.git). SIL Open Font License 1.1 (texto abajo).
- **Oswald** — Copyright 2016 The Oswald Project Authors (https://github.com/googlefonts/OswaldFont). SIL Open Font License 1.1 (texto abajo).
- **Montserrat** — Copyright 2011 The Montserrat Project Authors (https://github.com/JulietaUla/Montserrat). SIL Open Font License 1.1 (texto abajo).
- **Archivo Black** — Copyright 2017 The Archivo Black Project Authors (https://github.com/Omnibus-Type/ArchivoBlack). SIL Open Font License 1.1 (texto abajo).
- **Righteous** — Copyright (c) 2011 by Brian J. Bonislawsky DBA Astigmatic (AOETI) (astigma@astigmatic.com), with Reserved Font Name "Righteous". SIL Open Font License 1.1 (texto abajo).
- **Fredoka** — Copyright 2016 The Fredoka Project Authors (https://github.com/hafontia/Fredoka-One). SIL Open Font License 1.1 (texto abajo).
- **Playfair Display** — Copyright 2017 The Playfair Display Project Authors (https://github.com/clauseggers/Playfair-Display), with Reserved Font Name "Playfair Display". SIL Open Font License 1.1 (texto abajo).
- **Merriweather** — Copyright 2024 The Merriweather Project Authors (https://github.com/EbenSorkin/Merriweather4) with Reserved Font Name "Merriweather". SIL Open Font License 1.1 (texto abajo).
- **Cinzel** — Copyright 2020 The Cinzel Project Authors (https://github.com/NDISCOVER/Cinzel). SIL Open Font License 1.1 (texto abajo).
- **Abril Fatface** — Copyright (c) 2011, Copyright (c) 2011, TypeTogether (www.type-together.com info@type-together.com), with Reserved Font Names "Abril" and "Abril Fatface". SIL Open Font License 1.1 (texto abajo).
- **Alfa Slab One** — Copyright 2016 The Alfa Slab One Project Authors (http://www.jmsole.cl | info@jmsole.cl), with Reserved Font Name "Alfa Slab". SIL Open Font License 1.1 (texto abajo).
- **Pacifico** — Copyright 2018 The Pacifico Project Authors (https://github.com/googlefonts/Pacifico). SIL Open Font License 1.1 (texto abajo).
- **Lobster** — Copyright 2010 The Lobster Project Authors (https://github.com/impallari/The-Lobster-Font), with Reserved Font Name "Lobster". SIL Open Font License 1.1 (texto abajo).
- **Dancing Script** — Copyright 2016 The Dancing Script Project Authors (https://github.com/googlefonts/DancingScript), with Reserved Font Name 'Dancing Script'. SIL Open Font License 1.1 (texto abajo).
- **Great Vibes** — Copyright 2010 The Great Vibes Pro Project Authors (https://github.com/googlefonts/great-vibes). SIL Open Font License 1.1 (texto abajo).
- **Satisfy** — Apache License 2.0 (texto abajo). Fuente original: Google Fonts.
- **Caveat** — Copyright 2014 The Caveat Project Authors (https://github.com/googlefonts/caveat). SIL Open Font License 1.1 (texto abajo).
- **Permanent Marker** — Apache License 2.0 (texto abajo). Fuente original: Google Fonts.
- **Bangers** — Copyright 2010 The Bangers Project Authors (https://github.com/googlefonts/bangers). SIL Open Font License 1.1 (texto abajo).
- **Special Elite** — Apache License 2.0 (texto abajo). Fuente original: Google Fonts.
- **IBM Plex Sans Condensed** — Copyright 2019 IBM Corp. All rights reserved. SIL Open Font License 1.1 (texto abajo).
- **IBM Plex Sans** — Copyright 2019 IBM Corp. All rights reserved. SIL Open Font License 1.1 (texto abajo).
- **IBM Plex Mono** — Copyright 2017 IBM Corp. All rights reserved. SIL Open Font License 1.1 (texto abajo).

---

## SIL Open Font License 1.1

SIL OPEN FONT LICENSE

Version 1.1 - 26 February 2007

PREAMBLE

The goals of the Open Font License (OFL) are to stimulate worldwide development of collaborative font projects, to support the font creation efforts of academic and linguistic communities, and to provide a free and open framework in which fonts may be shared and improved in partnership with others.

The OFL allows the licensed fonts to be used, studied, modified and redistributed freely as long as they are not sold by themselves. The fonts, including any derivative works, can be bundled, embedded, redistributed and/or sold with any software provided that any reserved names are not used by derivative works. The fonts and derivatives, however, cannot be released under any other type of license. The requirement for fonts to remain under this license does not apply to any document created using the fonts or their derivatives.

DEFINITIONS

"Font Software" refers to the set of files released by the Copyright Holder(s) under this license and clearly marked as such. This may include source files, build scripts and documentation.

"Reserved Font Name" refers to any names specified as such after the copyright statement(s).

"Original Version" refers to the collection of Font Software components as distributed by the Copyright Holder(s).

"Modified Version" refers to any derivative made by adding to, deleting, or substituting — in part or in whole — any of the components of the Original Version, by changing formats or by porting the Font Software to a new environment.

"Author" refers to any designer, engineer, programmer, technical writer or other person who contributed to the Font Software.

PERMISSION & CONDITIONS

Permission is hereby granted, free of charge, to any person obtaining a copy of the Font Software, to use, study, copy, merge, embed, modify, redistribute, and sell modified and unmodified copies of the Font Software, subject to the following conditions:

1) Neither the Font Software nor any of its individual components, in Original or Modified Versions, may be sold by itself.

2) Original or Modified Versions of the Font Software may be bundled, redistributed and/or sold with any software, provided that each copy contains the above copyright notice and this license. These can be included either as stand-alone text files, human-readable headers or in the appropriate machine-readable metadata fields within text or binary files as long as those fields can be easily viewed by the user.

3) No Modified Version of the Font Software may use the Reserved Font Name(s) unless explicit written permission is granted by the corresponding Copyright Holder. This restriction only applies to the primary font name as presented to the users.

4) The name(s) of the Copyright Holder(s) or the Author(s) of the Font Software shall not be used to promote, endorse or advertise any Modified Version, except to acknowledge the contribution(s) of the Copyright Holder(s) and the Author(s) or with their explicit written permission.

5) The Font Software, modified or unmodified, in part or in whole, must be distributed entirely under this license, and must not be distributed under any other license. The requirement for fonts to remain under this license does not apply to any document created using the Font Software.

TERMINATION

This license becomes null and void if any of the above conditions are not met.

DISCLAIMER

THE FONT SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO ANY WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT OF COPYRIGHT, PATENT, TRADEMARK, OR OTHER RIGHT. IN NO EVENT SHALL THE COPYRIGHT HOLDER BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, INCLUDING ANY GENERAL, SPECIAL, INDIRECT, INCIDENTAL, OR CONSEQUENTIAL DAMAGES, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF THE USE OR INABILITY TO USE THE FONT SOFTWARE OR FROM OTHER DEALINGS IN THE FONT SOFTWARE.

---

## Apache License 2.0

Apache License
Version 2.0, January 2004
http://www.apache.org/licenses/

TERMS AND CONDITIONS FOR USE, REPRODUCTION, AND DISTRIBUTION

1. Definitions.

"License" shall mean the terms and conditions for use, reproduction, and distribution as defined by Sections 1 through 9 of this document.

"Licensor" shall mean the copyright owner or entity authorized by the copyright owner that is granting the License.

"Legal Entity" shall mean the union of the acting entity and all other entities that control, are controlled by, or are under common control with that entity. For the purposes of this definition, "control" means (i) the power, direct or indirect, to cause the direction or management of such entity, whether by contract or otherwise, or (ii) ownership of fifty percent (50%) or more of the outstanding shares, or (iii) beneficial ownership of such entity.

"You" (or "Your") shall mean an individual or Legal Entity exercising permissions granted by this License.

"Source" form shall mean the preferred form for making modifications, including but not limited to software source code, documentation source, and configuration files.

"Object" form shall mean any form resulting from mechanical transformation or translation of a Source form, including but not limited to compiled object code, generated documentation, and conversions to other media types.

"Work" shall mean the work of authorship, whether in Source or Object form, made available under the License, as indicated by a copyright notice that is included in or attached to the work (an example is provided in the Appendix below).

"Derivative Works" shall mean any work, whether in Source or Object form, that is based on (or derived from) the Work and for which the editorial revisions, annotations, elaborations, or other modifications represent, as a whole, an original work of authorship. For the purposes of this License, Derivative Works shall not include works that remain separable from, or merely link (or bind by name) to the interfaces of, the Work and Derivative Works thereof.

"Contribution" shall mean any work of authorship, including the original version of the Work and any modifications or additions to that Work or Derivative Works thereof, that is intentionally submitted to Licensor for inclusion in the Work by the copyright owner or by an individual or Legal Entity authorized to submit on behalf of the copyright owner. For the purposes of this definition, "submitted" means any form of electronic, verbal, or written communication sent to the Licensor or its representatives, including but not limited to communication on electronic mailing lists, source code control systems, and issue tracking systems that are managed by, or on behalf of, the Licensor for the purpose of discussing and improving the Work, but excluding communication that is conspicuously marked or otherwise designated in writing by the copyright owner as "Not a Contribution."

"Contributor" shall mean Licensor and any individual or Legal Entity on behalf of whom a Contribution has been received by Licensor and subsequently incorporated within the Work.

2. Grant of Copyright License. Subject to the terms and conditions of this License, each Contributor hereby grants to You a perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable copyright license to reproduce, prepare Derivative Works of, publicly display, publicly perform, sublicense, and distribute the Work and such Derivative Works in Source or Object form.

3. Grant of Patent License. Subject to the terms and conditions of this License, each Contributor hereby grants to You a perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable (except as stated in this section) patent license to make, have made, use, offer to sell, sell, import, and otherwise transfer the Work, where such license applies only to those patent claims licensable by such Contributor that are necessarily infringed by their Contribution(s) alone or by combination of their Contribution(s) with the Work to which such Contribution(s) was submitted. If You institute patent litigation against any entity (including a cross-claim or counterclaim in a lawsuit) alleging that the Work or a Contribution incorporated within the Work constitutes direct or contributory patent infringement, then any patent licenses granted to You under this License for that Work shall terminate as of the date such litigation is filed.

4. Redistribution. You may reproduce and distribute copies of the Work or Derivative Works thereof in any medium, with or without modifications, and in Source or Object form, provided that You meet the following conditions:

     (a) You must give any other recipients of the Work or Derivative Works a copy of this License; and

     (b) You must cause any modified files to carry prominent notices stating that You changed the files; and

     (c) You must retain, in the Source form of any Derivative Works that You distribute, all copyright, patent, trademark, and attribution notices from the Source form of the Work, excluding those notices that do not pertain to any part of the Derivative Works; and

     (d) If the Work includes a "NOTICE" text file as part of its distribution, then any Derivative Works that You distribute must include a readable copy of the attribution notices contained within such NOTICE file, excluding those notices that do not pertain to any part of the Derivative Works, in at least one of the following places: within a NOTICE text file distributed as part of the Derivative Works; within the Source form or documentation, if provided along with the Derivative Works; or, within a display generated by the Derivative Works, if and wherever such third-party notices normally appear. The contents of the NOTICE file are for informational purposes only and do not modify the License. You may add Your own attribution notices within Derivative Works that You distribute, alongside or as an addendum to the NOTICE text from the Work, provided that such additional attribution notices cannot be construed as modifying the License.

     You may add Your own copyright statement to Your modifications and may provide additional or different license terms and conditions for use, reproduction, or distribution of Your modifications, or for any such Derivative Works as a whole, provided Your use, reproduction, and distribution of the Work otherwise complies with the conditions stated in this License.

5. Submission of Contributions. Unless You explicitly state otherwise, any Contribution intentionally submitted for inclusion in the Work by You to the Licensor shall be under the terms and conditions of this License, without any additional terms or conditions. Notwithstanding the above, nothing herein shall supersede or modify the terms of any separate license agreement you may have executed with Licensor regarding such Contributions.

6. Trademarks. This License does not grant permission to use the trade names, trademarks, service marks, or product names of the Licensor, except as required for reasonable and customary use in describing the origin of the Work and reproducing the content of the NOTICE file.

7. Disclaimer of Warranty. Unless required by applicable law or agreed to in writing, Licensor provides the Work (and each Contributor provides its Contributions) on an "AS IS" BASIS, WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied, including, without limitation, any warranties or conditions of TITLE, NON-INFRINGEMENT, MERCHANTABILITY, or FITNESS FOR A PARTICULAR PURPOSE. You are solely responsible for determining the appropriateness of using or redistributing the Work and assume any risks associated with Your exercise of permissions under this License.

8. Limitation of Liability. In no event and under no legal theory, whether in tort (including negligence), contract, or otherwise, unless required by applicable law (such as deliberate and grossly negligent acts) or agreed to in writing, shall any Contributor be liable to You for damages, including any direct, indirect, special, incidental, or consequential damages of any character arising as a result of this License or out of the use or inability to use the Work (including but not limited to damages for loss of goodwill, work stoppage, computer failure or malfunction, or any and all other commercial damages or losses), even if such Contributor has been advised of the possibility of such damages.

9. Accepting Warranty or Additional Liability. While redistributing the Work or Derivative Works thereof, You may choose to offer, and charge a fee for, acceptance of support, warranty, indemnity, or other liability obligations and/or rights consistent with this License. However, in accepting such obligations, You may act only on Your own behalf and on Your sole responsibility, not on behalf of any other Contributor, and only if You agree to indemnify, defend, and hold each Contributor harmless for any liability incurred by, or claims asserted against, such Contributor by reason of your accepting any such warranty or additional liability.

END OF TERMS AND CONDITIONS

APPENDIX: How to apply the Apache License to your work.

To apply the Apache License to your work, attach the following boilerplate notice, with the fields enclosed by brackets "[]" replaced with your own identifying information. (Don't include the brackets!)  The text should be enclosed in the appropriate comment syntax for the file format. We also recommend that a file or class name and description of purpose be included on the same "printed page" as the copyright notice for easier identification within third-party archives.

Copyright [yyyy] [name of copyright owner]

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.

---

## MIT License (ONNX Runtime Web; exportación ONNX de rembg)

MIT License

Copyright (c) Microsoft Corporation (ONNX Runtime) · Copyright (c) 2020 Daniel Gatis (rembg)

Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

---

## Boost Software License 1.0

Boost Software License - Version 1.0 - August 17th, 2003

Permission is hereby granted, free of charge, to any person or organization obtaining a copy of the software and accompanying documentation covered by this license (the "Software") to use, reproduce, display, distribute, execute, and transmit the Software, and to prepare derivative works of the Software, and to permit third-parties to whom the Software is furnished to do so, all subject to the following:

The copyright notices in the Software and this entire statement, including the above license grant, this restriction and the following disclaimer, must be included in all copies of the Software, in whole or in part, and all derivative works of the Software, unless such copies or derivative works are solely in the form of machine-executable object code generated by a source language processor.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE, TITLE AND NON-INFRINGEMENT. IN NO EVENT SHALL THE COPYRIGHT HOLDERS OR ANYONE DISTRIBUTING THE SOFTWARE BE LIABLE FOR ANY DAMAGES OR OTHER LIABILITY, WHETHER IN CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

---

## The Unlicense

This is free and unencumbered software released into the public domain.

Anyone is free to copy, modify, publish, use, compile, sell, or distribute this software, either in source code form or as a compiled binary, for any purpose, commercial or non-commercial, and by any means.

In jurisdictions that recognize copyright laws, the author or authors of this software dedicate any and all copyright interest in the software to the public domain. We make this dedication for the benefit of the public at large and to the detriment of our heirs and
successors. We intend this dedication to be an overt act of relinquishment in perpetuity of all present and future rights to this software under copyright law.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

For more information, please refer to <http://unlicense.org/>

## ISC License (earcut)

Copyright (c) 2016, Mapbox

Permission to use, copy, modify, and/or distribute this software for any purpose with or without fee is hereby granted, provided that the above copyright notice and this permission notice appear in all copies.

THE SOFTWARE IS PROVIDED "AS IS" AND THE AUTHOR DISCLAIMS ALL WARRANTIES WITH REGARD TO THIS SOFTWARE INCLUDING ALL IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS. IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR ANY SPECIAL, DIRECT, INDIRECT, OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES WHATSOEVER RESULTING FROM LOSS OF USE, DATA OR PROFITS, WHETHER IN AN ACTION OF CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION, ARISING OUT OF OR IN CONNECTION WITH THE USE OR PERFORMANCE OF THIS SOFTWARE.

## BSD 3-Clause License (Real-ESRGAN)

Copyright (c) 2021, Xintao Wang
All rights reserved.

Redistribution and use in source and binary forms, with or without modification, are permitted provided that the following conditions are met:

1. Redistributions of source code must retain the above copyright notice, this list of conditions and the following disclaimer.

2. Redistributions in binary form must reproduce the above copyright notice, this list of conditions and the following disclaimer in the documentation and/or other materials provided with the distribution.

3. Neither the name of the copyright holder nor the names of its contributors may be used to endorse or promote products derived from this software without specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS" AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE) ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE POSSIBILITY OF SUCH DAMAGE.

## MIT License (Informative Drawings)

Copyright (c) 2022 Caroline Chan

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
