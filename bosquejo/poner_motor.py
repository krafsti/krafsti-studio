#!/usr/bin/env python3
"""Pone el motor de cálculo del Bosquejo 3D (planegcs) dentro de index.html. Sirve para cambiarlo por otra versión.
En la raíz del proyecto:  npm i --no-save @salusoft89/planegcs@1.3.0 esbuild   y luego   python3 bosquejo/poner_motor.py"""
import base64,pathlib,re,subprocess
R=pathlib.Path(__file__).resolve().parent.parent; P=R/'node_modules/@salusoft89/planegcs/dist/planegcs_dist/planegcs.wasm'
subprocess.run([str(R/'node_modules/.bin/esbuild'),str(R/'bosquejo/motor.js'),'--bundle','--format=iife','--minify','--platform=browser','--external:node:*','--external:fs','--external:path','--external:url','--external:module','--define:import.meta.url="file:///x"','--outfile='+str(R/'bosquejo/motor.min.js')],check=True)
js=(R/'bosquejo/motor.min.js').read_text().replace('</script','<\\/script'); (R/'bosquejo/motor.min.js').unlink(); w=base64.b64encode(P.read_bytes()).decode()
s=(R/'index.html').read_text(encoding='utf-8')
s,n=re.subn(r'(<!-- MOTOR planegcs -->).*?(<!-- /MOTOR -->)',lambda m:m[1]+f'\n<script type="application/octet-stream" id="krGcsWasm">{w}</script>\n<script>{js}</script>\n'+m[2],s,flags=re.S); assert n==1
(R/'index.html').write_text(s,encoding='utf-8'); (R/'bosquejo/planegcs.wasm').write_bytes(P.read_bytes()); print('Motor puesto.')
