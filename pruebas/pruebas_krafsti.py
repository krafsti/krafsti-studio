#!/usr/bin/env python3
"""Pruebas de Krafsti Studio (desde la 1.32; en la 1.34 se suman Guardar, carpetas, el trabajo de Vectorizar y el MCP). Comprueban en Chrome (Playwright) todo lo importante de la herramienta,
sin internet: la prueba bloquea cualquier petición fuera del archivo y falla si la página pide algo.

Uso:   python3 pruebas_krafsti.py Krafsti_Studio_v1.32.html  [--capturas carpeta]  [--sin-ia]

(1.38) «Quitar fondo con IA» descarga el modelo de https://krafsti.github.io/krafsti-studio/ia/: la prueba lo sirve desde la carpeta
ia/ que está junto al HTML (sin internet). Esa parte tarda un par de minutos; con --sin-ia se salta.
Hace falta:  pip install playwright pillow pikepdf ezdxf psd-tools  y  playwright install chromium

Para llegar por dentro a la herramienta, la prueba hace una copia del HTML con un «gancho» (window.__T) dentro de Componer.
Al final escribe cuántas comprobaciones pasaron y sale con error si alguna falló.
"""
import asyncio, base64, io, json, pathlib, re, sys, tempfile
from playwright.async_api import async_playwright

HTML = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith('--') else 'Krafsti_Studio_v1.32.html').resolve()
SHOTS = pathlib.Path(sys.argv[sys.argv.index('--capturas') + 1]) if '--capturas' in sys.argv else None
if SHOTS: SHOTS.mkdir(parents=True, exist_ok=True)

src = HTML.read_text(encoding='utf-8')
HOOK = "  window.__T=new Proxy({},{get:(_,k)=>eval(k)});   // solo en la copia de prueba\n"
MARK = "  document.querySelectorAll('[data-bool]').forEach("
assert MARK in src, 'no encuentro dónde poner el gancho de prueba'
TEST = pathlib.Path(tempfile.gettempdir()) / ('prueba_' + HTML.name)
TEST.write_text(src.replace(MARK, HOOK + MARK, 1), encoding='utf-8')

OK, FAIL, NET, ERRS = [], [], [], []
IA_DIR = HTML.parent / 'ia'; IA_URL = 'https://krafsti.github.io/krafsti-studio/ia/'; IA_PEDIDOS = []
HEIC_URL = 'https://krafsti.github.io/krafsti-studio/heic/'; HEIC_PEDIDOS = []
PDF_DIR = HTML.parent / 'pdf'; PDF_URL = 'https://krafsti.github.io/krafsti-studio/pdf/'; PDF_PEDIDOS = []
COLOR_DIR = HTML.parent / 'color'; COLOR_URL = 'https://krafsti.github.io/krafsti-studio/color/'; COLOR_PEDIDOS = []
FIX = pathlib.Path(__file__).resolve().parent   # dibujos de prueba (adorno.svg, adorno.pdf)
SIN_IA = '--sin-ia' in sys.argv or not (IA_DIR / 'isnet-krafsti.onnx').exists()
def check(name, cond, info=''):
    (OK if cond else FAIL).append(name)
    print(('  ✔ ' if cond else '  ✘ ') + name + (f'  [{info}]' if info != '' else ''))

async def route(r):
    u = r.request.url
    if u.startswith(('file:', 'data:', 'blob:')): return await r.continue_()
    if u.startswith(IA_URL) and (IA_DIR / u[len(IA_URL):]).is_file():   # (1.38) los archivos de la IA, desde la carpeta ia/
        IA_PEDIDOS.append(u[len(IA_URL):]); return await r.fulfill(status=200, path=str(IA_DIR / u[len(IA_URL):]), headers={'access-control-allow-origin': '*'})
    if u.startswith(PDF_URL) and (PDF_DIR / u[len(PDF_URL):]).is_file():   # (1.39) el lector de PDF, desde la carpeta pdf/
        PDF_PEDIDOS.append(u[len(PDF_URL):]); return await r.fulfill(status=200, path=str(PDF_DIR / u[len(PDF_URL):]), headers={'access-control-allow-origin': '*'})
    if u.startswith(HEIC_URL) and (HTML.parent / 'heic' / u[len(HEIC_URL):]).is_file():   # (1.72) el lector de HEIC
        HEIC_PEDIDOS.append(u[len(HEIC_URL):]); return await r.fulfill(status=200, path=str(HTML.parent / 'heic' / u[len(HEIC_URL):]), headers={'access-control-allow-origin': '*'})
    if u.startswith(COLOR_URL) and (COLOR_DIR / u[len(COLOR_URL):]).is_file():   # (1.43) el motor de color y los perfiles, desde la carpeta color/
        COLOR_PEDIDOS.append(u[len(COLOR_URL):]); return await r.fulfill(status=200, path=str(COLOR_DIR / u[len(COLOR_URL):]), headers={'access-control-allow-origin': '*'})
    NET.append(u); await r.abort()

PNG_JS = """([w,h,draw,input])=>{ const c=document.createElement('canvas'); c.width=w; c.height=h; const g=c.getContext('2d'); (new Function('g',draw))(g);
  return new Promise(ok=>c.toBlob(b=>{ const dt=new DataTransfer(); dt.items.add(new File([b],'prueba.png',{type:'image/png'})); const i=document.getElementById(input); i.files=dt.files; i.dispatchEvent(new Event('change')); ok(); })); }"""

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--use-gl=swiftshader', '--enable-unsafe-swiftshader'])   # (1.56) WebGL para la vista previa 3D
        # (1.49) la guía se abre sola la primera vez: en las pruebas no (se comprueba aparte, al final)
        ctx0 = await b.new_context(viewport={'width': 1366, 'height': 768})
        pg0 = await ctx0.new_page(); await pg0.route('**/*', route); await pg0.goto(TEST.as_uri()); await pg0.wait_for_timeout(1500)
        guia0 = [await pg0.is_visible('#guide'), await pg0.text_content('#guideH')]
        await pg0.click('#guideClose'); await pg0.reload(); await pg0.wait_for_timeout(1500); guia0.append(await pg0.is_visible('#guide'))
        await ctx0.close()
        ctx = await b.new_context(viewport={'width': 1600, 'height': 950})
        await ctx.add_init_script('window.__krNoAutoGuia=true; window.__krAutoAsk=true; window.__krHilos=0; const W0=window.Worker; window.Worker=class extends W0{ constructor(...a){ super(...a); window.__krHilos++; } }')
        pg = await ctx.new_page()
        pg.on('pageerror', lambda e: ERRS.append(str(e)))
        await pg.route('**/*', route)
        await pg.goto(TEST.as_uri()); await pg.wait_for_timeout(800)
        ev = pg.evaluate
        T = lambda js: ev(js)
        async def toast(): return await pg.text_content('#edToast')
        async def shot(n):
            if SHOTS: await pg.screenshot(path=str(SHOTS / f'{n}.png'))
        async def add(sel):
            await ev("()=>__T.edPane('add')"); await pg.click(sel)
        async def clear():
            await ev("()=>{ const T=__T; T.ED.layers.length=0; T.ED.sel=null; T.ED.msel.clear(); T.ED.selection=null; T.ED.W=T.ED.H=2000; T.ED.shape='rect'; T.edSyncCanvasUI(); T.edSelChanged(); T.edFit(); }")
        async def scr(x, y):
            return await ev("([x,y])=>{ const r=document.getElementById('edCanvas').getBoundingClientRect(), S=__T.edScr({x,y}); return [r.left+S.x, r.top+S.y]; }", [x, y])
        rows = pg.locator('#edLayerList .edl2')
        async def pick2():
            await rows.nth(0).click(); await rows.nth(1).click(modifiers=['Control'])

        print('Arranque')
        ver = await pg.text_content('#ver')
        check('la cabecera dice la versión', bool(re.match(r'Versión 1\.\d+', ver)), ver)

        print('Vectorizar')
        await pg.click('#tabVec')
        await pg.wait_for_timeout(1500); r = await ev("()=>[document.getElementById('colors').value,+document.getElementById('sPaths').textContent,document.querySelectorAll('#tplGal .tplcard img[src^=\"data:image/jpeg\"]').length,[...document.querySelectorAll('#tplGal img')].every(i=>i.decode)]"); col0 = r[0]
        await ev("()=>document.getElementById('tplDlg').showModal()"); await pg.wait_for_timeout(300); r += [await ev("()=>[...document.querySelectorAll('#tplGal img')].filter(i=>i.naturalWidth===440 && i.offsetHeight>50).length")]; await ev("()=>document.getElementById('tplDlg').close()")
        await ev(PNG_JS, [400, 300, "g.fillStyle='#fff'; g.fillRect(0,0,400,300); g.fillStyle='#d94f30'; g.beginPath(); g.arc(200,150,100,0,7); g.fill(); g.fillStyle='#1f4e5f'; g.fillRect(40,40,80,60);", 'file'])
        await pg.wait_for_timeout(2500)
        st = await pg.text_content('#status'); n = int(await pg.text_content('#sPaths') or 0)
        col1 = await ev("()=>document.getElementById('colors').value"); check('(1.74) ejemplo del colibrí con sus 6 colores, que vuelven a los normales con tu imagen; las 7 plantillas llevan foto', col0 == '6' and col1 == '4' and r[1] > 5 and r[4] == 7, [r, col1])
        check('traza una imagen', st.startswith('Listo') and n > 0, f'{st} · {n} formas')
        # (1.63) relieve: la profundidad de la IA (aquí, inventada: de izquierda a derecha) se mezcla con las zonas según «Cuánto manda la IA»
        modo0 = await ev("()=>document.querySelector('input[name=mode]:checked').id")
        await ev("()=>{ const r=document.getElementById('m-rel'); r.checked=true; r.dispatchEvent(new Event('change')); }"); await pg.wait_for_timeout(1500)
        r = await ev("""async()=>{ const S=__T.S, en=document.getElementById('relAI').disabled, d=new Float32Array(40*30); for(let i=0;i<d.length;i++) d[i]=(i%40)/39;
          S.depth={img:S.img,w:40,h:30,d}; __T.relDepthUI(); const r=document.getElementById('relAI');
          const mide=async v=>{ r.value=v; const c=await __T.relHeightCanvas(400,300), g=c.getContext('2d').getImageData(0,0,400,300).data, a=(x,y)=>g[(y*400+x)*4]; return [a(110,150),a(290,150),a(5,295)]; };
          const z=await mide(0), m=await mide(100); r.value=0; S.depth=null; __T.relDepthUI();
          return {en, z, m, vis:!document.getElementById('fRelAI').hidden}; }""")
        check('(1.63) relieve: «Cuánto manda la IA» desactivado hasta calcular; a 100 lo cercano sube y el fondo quitado sigue igual que sin IA',
              r['en'] and r['vis'] and r['z'][0] == r['z'][1] and r['m'][1] > r['m'][0] + 100 and r['m'][2] == r['z'][2], r)
        await ev("(id)=>{ const r=document.getElementById(id); r.checked=true; r.dispatchEvent(new Event('change')); }", modo0); await pg.wait_for_timeout(1500)

        print('Retocar')
        await pg.click('#tabBg')
        await ev(PNG_JS, [400, 300, "g.fillStyle='#fff'; g.fillRect(0,0,400,300); g.fillStyle='#2a9d8f'; g.fillRect(120,80,160,140);", 'bgFile'])
        await pg.wait_for_timeout(800); await pg.click('#bgAuto'); await pg.wait_for_timeout(800)
        st = await pg.text_content('#bgStatus')
        check('quita el fondo de los bordes', 'quitado' in st, st)

        print('Componer: formas y esquinas')
        await pg.click('#tabEd'); await pg.wait_for_timeout(800)
        fonts = await ev("()=>['Bebas Neue','Pacifico','Great Vibes','IBM Plex Sans'].every(f=>document.fonts.check(`400 40px \"${f}\"`))")
        check('las fuentes van dentro del archivo', fonts)
        await add('[data-shape=rect]')
        r0 = await T("()=>{ const L=__T.edSelL(); return [L.sh.w,L.sh.h]; }")
        h = await T("()=>{ const T=__T, L=T.edSelL(), h=T.edHandles(L), r=document.getElementById('edCanvas').getBoundingClientRect(); return [r.left+h.c[2].x, r.top+h.c[2].y]; }")
        await pg.mouse.move(*h); await pg.mouse.down(); await pg.mouse.move(h[0] + 80, h[1] + 10, steps=5); await pg.mouse.up()
        r1 = await T("()=>{ const L=__T.edSelL(); return [L.sh.w,L.sh.h]; }")
        check('tirar de una esquina no deforma', abs(r1[0] / r1[1] - r0[0] / r0[1]) < 0.01 and r1[0] > r0[0], f'{r0} → {r1}')
        h = await T("()=>{ const T=__T, L=T.edSelL(), h=T.edHandles(L), r=document.getElementById('edCanvas').getBoundingClientRect(); return [r.left+h.c[2].x, r.top+h.c[2].y]; }")
        await pg.keyboard.down('Shift'); await pg.mouse.move(*h); await pg.mouse.down(); await pg.mouse.move(h[0] + 60, h[1] - 60, steps=5); await pg.mouse.up(); await pg.keyboard.up('Shift')
        r2 = await T("()=>{ const L=__T.edSelL(); return [L.sh.w,L.sh.h]; }")
        check('con Mayúsculas sí deforma', abs(r2[0] / r2[1] - r1[0] / r1[1]) > 0.1, f'{r2}')

        print('Unir y restar')
        await clear(); await add('[data-shape=ellipse]'); await add('[data-shape=ellipse]')
        await T("()=>{ const L=__T.ED.layers; L[1].sh.w=L[1].sh.h=120; L[1].x=1000; L[1].y=700; __T.edSelChanged(); }")
        await pick2(); await pg.click('[data-bool=minus]'); await pg.wait_for_timeout(300)
        r = await T("()=>{ const L=__T.edSelL(); return {n:__T.ED.layers.length,more:(L.p.more||[]).length}; }")
        check('llavero: círculo menos círculo da una forma con agujero', r['n'] == 1 and r['more'] == 1, r)
        a = await T("()=>{ const T=__T, L=T.edSelL(), C=T.edSrc(L), g=C.c.getContext('2d'), k=C.c.width/C.w; const at=(x,y)=>g.getImageData(Math.round(x*k),Math.round(y*k),1,1).data[3]; return [at(1000-L.x+C.w/2,700-L.y+C.h/2), at(C.w/2,C.h/2+200)]; }")
        check('el agujero se ve transparente', a == [0, 255], a)
        await pg.click('#edPenEdit'); await pg.wait_for_timeout(150)
        pt = await T("()=>{ const T=__T, L=T.edSelL(), q=L.p.more[0][0], A=T.edScr(T.edL2D(L,q.x,q.y)), r=document.getElementById('edCanvas').getBoundingClientRect(); return [r.left+A.x, r.top+A.y, L.p.more[0].length]; }")
        await pg.mouse.move(pt[0], pt[1]); await pg.mouse.down(); await pg.mouse.move(pt[0] + 20, pt[1] + 8, steps=4); await pg.mouse.up()
        check('con la pluma se edita el agujero', await T("()=>__T.edSelL().p.pts.length") == pt[2])
        await pg.click('#edToolMove')
        await ev("()=>{ __T.edUndo(); __T.edUndo(); }")
        check('deshacer devuelve las dos capas', await T("()=>__T.ED.layers.map(L=>L.type).join(',')") == 'shape,shape')
        await shot('1_llavero')

        await clear(); await add('[data-shape=rect]')
        await T("()=>{ const L=__T.edSelL(); L.sh.w=1300; L.sh.h=520; L.sh.fill.t='none'; L.sh.sw=40; __T.edSelChanged(); }")
        await add('#edAddText'); await pg.fill('#edText', 'KRAFSTI'); await pg.dispatch_event('#edText', 'input')
        await T("()=>{ const L=__T.edSelL(); L.t.size=420; L.t.font='Bebas Neue'; L.y+=40; __T.edSelChanged(); }"); await pg.wait_for_timeout(400)
        await pick2(); await pg.click('[data-bool=union]'); await pg.wait_for_timeout(1200)
        r = await T("()=>{ const L=__T.edSelL(); return {n:__T.ED.layers.length,c:1+(L.p.more||[]).length}; }")
        check('texto + marco sin relleno: unir', r['n'] == 1 and r['c'] == 11, r)
        await ev("()=>{ const r=document.getElementById('esm-cut'); r.checked=true; r.dispatchEvent(new Event('change')); }")
        svg = await ev("async()=>(await __T.edBuildSvg()).svg")
        check('SVG «Solo contornos» con todos los contornos', sum(x.count('M') for x in re.findall(r'<path d="([^"]+)"', svg)) == 11)
        await ev("()=>{ const r=document.getElementById('esm-look'); r.checked=true; r.dispatchEvent(new Event('change')); }")
        check('SVG «Como se ve» con relleno par-impar', 'fill-rule="evenodd"' in await ev("async()=>(await __T.edBuildSvg()).svg"))

        await clear(); await add('#edAddText'); await pg.fill('#edText', 'Hola papá'); await pg.dispatch_event('#edText', 'input')
        await T("()=>{ const L=__T.edSelL(); L.t.size=300; L.t.font='Pacifico'; __T.edSelChanged(); }"); await pg.wait_for_timeout(500)
        b0 = await T("()=>{ const b=__T.edInkBox(__T.edSelL()); return [b.x0,b.y0,b.x1,b.y1]; }")
        await pg.click('#edBoolShape'); await pg.wait_for_timeout(1200)
        b1 = await T("()=>{ const b=__T.edInkBox(__T.edSelL()); return [b.x0,b.y0,b.x1,b.y1]; }")
        check('«Convertir en forma» cuadra con lo que se ve', max(abs(b0[i] - b1[i]) for i in range(4)) < 3, [round(v - w, 1) for v, w in zip(b1, b0)])
        check('las letras a mano quedan enlazadas', await T("()=>1+(__T.edSelL().p.more||[]).length") == 14)
        await shot('2_letras')

        await clear()
        await ev(PNG_JS, [800, 600, "g.fillStyle='#264653'; g.fillRect(0,0,800,600);", 'edFile']); await pg.wait_for_timeout(700)
        await add('[data-shape=ellipse]')
        await T("()=>{ const T=__T, L=T.edSelL(), I=T.ED.layers[0]; L.sh.w=L.sh.h=90; L.x=I.x; L.y=I.y-200; T.edSelChanged(); }")
        await pick2(); await pg.click('[data-bool=minus]'); await pg.wait_for_timeout(400)
        r = await T("()=>{ const L=__T.edSelL(); return [L.type,!!L.mask]; }")
        check('foto menos círculo: la foto lleva máscara', r == ['img', True], r)
        await clear(); await add('[data-shape=star]'); await add('[data-shape=ellipse]')
        await pick2(); await ev("()=>{ document.getElementById('edBoolKeep').checked=true; }")
        await pg.click('[data-bool=xor]'); await pg.wait_for_timeout(300)
        check('«Guardar las capas originales» las deja ocultas', await T("()=>__T.ED.layers.filter(L=>!L.vis).length") == 2)
        await ev("()=>{ document.getElementById('edBoolKeep').checked=false; }")
        await pg.click('#edToSel'); await pg.wait_for_timeout(150)
        check('una forma con agujeros pasa a selección con sus contornos', await T("()=>Array.isArray(__T.ED.selection.pts[0]) && __T.ED.selection.pts.length>1"))
        await pg.click('#edSelClear')

        print('Pluma: elegir otra ranura (1.69)')
        await clear()
        await ev("""()=>{ const T=__T, q=(x,y)=>({x,y,ix:0,iy:0,ox:0,oy:0,smooth:false}), R=(x0,y0,x1,y1)=>[q(x0,y0),q(x1,y0),q(x1,y1),q(x0,y1)];
          const L={id:++T.ED.seq,type:'path',x:1000,y:1000,s:1,rot:0,fh:false,fv:false,op:100,vis:true,lock:false,
            p:{pts:R(-900,-600,900,600),more:[R(-800,-300,800,-200),R(-800,200,800,300)],closed:true,fill:{t:'solid',c1:'#2b6cb0',c2:'#f2a541',c3:'#1f4e5f',three:false,ang:0},sw:0,sc:'#1c1a17'}};
          T.ED.layers.push(L); T.ED.sel=L.id; T.ED.pIdx=-1; T.edSelChanged(); T.edSetTool('pen'); T.ED.undo.length=0; T.ED.redo.length=0; }""")
        pl_est = "()=>{ const E=__T.ED, L=E.layers[0]; __T.edFlush(); return {capas:E.layers.length, n:L?[L.p.pts.length,...L.p.more.map(r=>r.length)]:[], y:L?Math.round(L.y+L.p.pts[0].y):0, dib:E.drawing, undo:E.undo.length}; }"
        async def pl_toca(x, y):
            a, b_ = await scr(x, y); await pg.mouse.move(a, b_); await pg.mouse.down(); await pg.mouse.up(); await pg.wait_for_timeout(60)
        pl_r = []
        for pl_x in (260, 487, 1000, 1333, 1710):   # a lo largo de una línea larga: ningún tramo «sordo»
            await pl_toca(pl_x, 700); pl_r.append(await T(pl_est)); await pg.wait_for_timeout(450)
            await pl_toca(pl_x, 1200); pl_r.append(await T(pl_est)); await pg.wait_for_timeout(450)
        check('(1.69) Pluma: tocar la línea de otra ranura solo la elige: ni puntos de más, ni trazos nuevos, ni pasos en Deshacer',
              all(r['capas'] == 1 and r['n'] == [4, 4, 4] and r['dib'] is None and r['undo'] == 0 for r in pl_r) and [r['y'] for r in pl_r] == [700, 1200] * 5, pl_r)
        await pl_toca(600, 700); await pl_toca(600, 700); pl_d = await T(pl_est)
        check('(1.69) Pluma: un doble clic en otra ranura tampoco añade puntos', pl_d['n'] == [4, 4, 4] and pl_d['y'] == 700 and pl_d['capas'] == 1, pl_d)
        await pg.wait_for_timeout(450); await pl_toca(613, 700); pl_e = await T(pl_est)
        pl_p = await T("()=>{ const L=__T.ED.layers[0], q=L.p.pts[__T.ED.pIdx]||{x:0,y:0}; return [Math.round(L.x+q.x), Math.round(L.y+q.y)]; }")
        check('(1.69) Pluma: con la ranura ya elegida, tocar su línea sí añade el punto, justo ahí', pl_e['n'][0] == 5 and pl_e['capas'] == 1 and abs(pl_p[0] - 613) <= 4 and abs(pl_p[1] - 700) <= 4, [pl_e, pl_p])
        await ev("()=>{ __T.edUndo(); }"); pl_f = await T(pl_est)
        check('(1.69) Pluma: Deshacer quita ese punto', pl_f['n'] == [4, 4, 4], pl_f)
        await ev("()=>{ const L=__T.ED.layers[0]; __T.ED.sel=L.id; __T.edSelChanged(); __T.edSetTool('pen'); }")
        a, b_ = await scr(200, 1300); a2, b2 = await scr(200, 1350)
        await pg.mouse.move(a, b_); await pg.mouse.down(); await pg.mouse.move(a2, b2, steps=5); await pg.mouse.up()
        pl_g = await T("()=>{ const L=__T.ED.layers[0], q=L.p.pts[__T.ED.pIdx]; return q?[Math.round(L.y+q.y), L.p.pts.length]:null; }")
        check('(1.69) Pluma: una esquina de otra ranura se elige y se arrastra en el mismo gesto', bool(pl_g) and abs(pl_g[0] - 1350) <= 4 and pl_g[1] == 4, pl_g)
        await ev("()=>__T.edSetTool('move')")

        print('Texto sobre una línea')
        await clear(); await pg.click('#edToolPen')
        for x, y, c in [(250, 1250, 0), (750, 850, 1), (1250, 1250, 1), (1750, 850, 0)]:
            sx, sy = await scr(x, y); await pg.mouse.move(sx, sy); await pg.mouse.down()
            if c: await pg.mouse.move(sx + 110, sy, steps=5)
            await pg.mouse.up()
        await pg.keyboard.press('Enter'); await pg.wait_for_timeout(150)
        await pg.locator('#edPadBar button', has_text='Guardar como trazado').first.click(); await pg.wait_for_timeout(150)
        check('la pluma guarda un trazado', await T("()=>__T.ED.layers.filter(L=>L.tz).length") == 1)
        await pg.click('#edRTabs [data-rp=paths]')
        await pg.locator('#edPathActs button', has_text='Texto encima').click(); await pg.wait_for_timeout(200)
        await pg.fill('#edText', 'Krafsti Studio'); await pg.dispatch_event('#edText', 'input'); await pg.wait_for_timeout(300)
        check('«Texto encima» pone el texto en el trazado', await T("()=>!!__T.edSelL().tp"))
        off0 = await T("()=>__T.edSelL().tp.off")
        c = await T("()=>{ const b=__T.edInkBox(__T.edSelL()); return [(b.x0+b.x1)/2,(b.y0+b.y1)/2]; }")
        sx, sy = await scr(*c); await pg.mouse.move(sx, sy); await pg.mouse.down(); await pg.mouse.move(sx + 40, sy, steps=5); await pg.mouse.up()
        check('arrastrar lo corre por la línea', await T("()=>__T.edSelL().tp.off") != off0)
        await add('[data-shape=ellipse]')
        await T("()=>{ const L=__T.edSelL(); L.sh.w=L.sh.h=500; L.x=1350; L.y=500; __T.edSelChanged(); }")
        await pg.click('#edTpFromShape'); await pg.fill('#edText', 'LLAVERO'); await pg.dispatch_event('#edText', 'input'); await pg.wait_for_timeout(300)
        b0 = await T("()=>{ const b=__T.edInkBox(__T.edSelL()); return b.x0; }")
        await T("()=>{ const c=__T.ED.layers.find(L=>L.type==='shape'); c.x+=100; __T.edDraw(); }")
        b1 = await T("()=>{ const b=__T.edInkBox(__T.edSelL()); return b.x0; }")
        check('si se mueve la forma, el texto va con ella', abs(b1 - b0 - 100) < 2, round(b1 - b0, 1))
        await pg.check('#edTpFlip')
        check('«Darle la vuelta»', await T("()=>__T.edSelL().tp.flip"))
        await shot('3_texto_en_linea')
        b0 = await T("()=>{ const L=__T.ED.layers.find(L=>L.tp&&L.t.text.startsWith('Krafsti')); const b=__T.edInkBox(L); return b.x0; }")
        await T("()=>{ const T=__T; T.ED.layers=T.ED.layers.filter(L=>!L.tz); T.edSelChanged(); }")
        b1 = await T("()=>{ const L=__T.ED.layers.find(L=>L.tp&&L.t.text.startsWith('Krafsti')); const b=__T.edInkBox(L); return b.x0; }")
        check('si se borra el trazado, el texto conserva su forma', abs(b0 - b1) < 0.5)

        print('SVG: letras tal como se ven')
        await clear(); await add('#edAddText'); await pg.fill('#edText', 'Hola'); await pg.dispatch_event('#edText', 'input')
        await T("()=>{ const L=__T.edSelL(); L.t.size=220; L.t.font='Pacifico'; L.t.color='#ff0000'; L.rot=-10; __T.edSelChanged(); }"); await pg.wait_for_timeout(400)
        diff = await ev("""async()=>{ const T=__T, svg=(await T.edBuildSvg()).svg; const W=500;
          const a=document.createElement('canvas'); a.width=a.height=W; const g=a.getContext('2d'); g.scale(W/T.ED.W,W/T.ED.H); T.ED.layers.forEach(L=>T.edDrawLayer(g,L,1));
          const img=new Image(); await new Promise(ok=>{ img.onload=ok; img.src='data:image/svg+xml;base64,'+btoa(unescape(encodeURIComponent(svg))); });
          const c=document.createElement('canvas'); c.width=c.height=W; c.getContext('2d').drawImage(img,0,0,W,W);
          const A=g.getImageData(0,0,W,W).data, B=c.getContext('2d').getImageData(0,0,W,W).data; let n=0,m=0; for(let i=3;i<A.length;i+=4){ if(A[i]>128) m++; if((A[i]>128)!==(B[i]>128)) n++; } return n/Math.max(1,m); }""")
        check('el SVG coincide con la pantalla', diff < 0.03, f'{diff*100:.1f} % distinto')

        print('Trazados, colores, desenfoque, duplicar')
        await clear(); await add('[data-shape=rect]'); await ev("()=>__T.edPane('layer')")
        await pg.click('#edToTz'); await pg.wait_for_timeout(200)
        check('«Guardar como trazado» de una forma', await T("()=>__T.ED.layers.filter(L=>L.tz).length==1 && __T.ED.layers.length==2"))
        await pg.click('#edRTabs [data-rp=layers]')
        await add('#edAddText'); await pg.fill('#edText', 'Aro'); await pg.dispatch_event('#edText', 'input')
        await T("()=>{ const L=__T.edSelL(); L.t.size=300; L.t.font='Bebas Neue'; L.y=1500; __T.edSelChanged(); }"); await pg.wait_for_timeout(300)
        await pg.click('#edToTz'); await pg.wait_for_timeout(600)
        check('«Guardar sus letras como trazado»', await T("()=>{ const z=__T.ED.layers.filter(L=>L.tz); return z.length==2 && (z[0].p.more||[]).length==5; }"))
        await pg.click('#edRTabs [data-rp=layers]')
        await T("()=>{ const T=__T, R=T.ED.layers.find(L=>L.type==='shape'); R.sh.fill.t='solid'; R.sh.fill.c1='#2a9d8f'; T.edSelect(T.ED.layers.find(L=>L.type==='text')); }")
        await pg.click('#edToolDrop')
        rp = await T("()=>{ const R=__T.ED.layers.find(L=>L.type==='shape'); return [R.x,R.y]; }")
        sx, sy = await scr(*rp); await pg.mouse.click(sx, sy); await pg.wait_for_timeout(200)
        check('«Tomar color» pinta la capa elegida y queda en el redondel', await T("()=>__T.ED.layers.find(L=>L.type==='text').t.color==='#2a9d8f' && __T.ED.cur==='#2a9d8f'"))
        await pg.click('#edPalBtn'); await pg.click('#edPalAddCur')
        await ev("()=>{ const i=document.getElementById('edPalPick'); i.value='#e9c46a'; i.dispatchEvent(new Event('change')); }")
        check('paleta del proyecto', await T("()=>JSON.stringify(__T.ED.pal)") == '["#2a9d8f","#e9c46a"]')
        check('la paleta se guarda con el proyecto', json.loads(await T("()=>__T.edProjectJSON()"))['doc'].get('Pal') == ['#2a9d8f', '#e9c46a'])
        await pg.mouse.click(5, 600)
        await add('[data-shape=ellipse]')
        w0 = await T("()=>__T.edSrc(__T.edSelL()).w")
        await ev("()=>__T.edPane('img')"); await pg.click('label[for=eis-blur]'); await pg.click('label[for=ebl-g]'); await pg.wait_for_timeout(300)
        w1 = await T("()=>__T.edSrc(__T.edSelL()).w")
        check('desenfoque normal (la capa crece con el margen)', w1 > w0, f'{w0} → {round(w1)}')
        await pg.click('label[for=ebl-m]'); await pg.wait_for_timeout(200)
        check('desenfoque de movimiento con dirección', await T("()=>__T.edSelL().fx.bl.t==='motion'") and await pg.is_visible('#edBlA'))
        await pg.click('label[for=ebl-no]'); await pg.wait_for_timeout(200)
        check('«Sin» lo quita', await T("()=>!__T.edSelL().fx"))
        await pg.click('label[for=eis-col]')
        await clear(); await add('[data-shape=star]'); await add('[data-shape=rect]'); await pick2()
        await pg.keyboard.press('Control+d'); await pg.wait_for_timeout(200)
        check('duplicar varias capas a la vez', await T("()=>__T.ED.layers.length==4 && __T.edSelSet().length==2"))

        print('Proyecto y copia automática')
        js = await T("()=>__T.edProjectJSON()")
        await ev("async(t)=>{ __T.ED.layers.length=0; await __T.edLoadProject(t,null); }", js); await pg.wait_for_timeout(300)
        check('guardar y abrir el proyecto', await T("()=>__T.ED.layers.length") == 4)
        await add('[data-shape=poly]')   # un cambio sin guardar
        await pg.wait_for_timeout(3200)
        pg.once('dialog', lambda d: asyncio.ensure_future(d.accept()))
        await pg.reload(); await pg.wait_for_timeout(1200)
        vis = await pg.is_visible('#edRecover')
        if vis: await pg.click('#edRecoverYes'); await pg.wait_for_timeout(600)
        check('tras recargar, ofrece recuperar el trabajo', vis and await T("()=>__T.ED.layers.length") == 5)

        print('1.34: Guardar, carpetas, trabajo de Vectorizar y asistentes')
        labels = await ev("()=>['dl','edSvg','edDl','bgDl','cAll'].map(i=>document.getElementById(i).textContent)")
        check('los botones dicen «Exportar» (desde la 1.49; antes «Guardar») y nunca «Descargar»', all(t.startswith('Exportar') for t in labels) and not await ev("()=>/Descargar/.test(document.body.innerText)"), labels)
        r = await ev("""async()=>{ const got={}; window.showSaveFilePicker=async o=>({name:o.suggestedName, async createWritable(){ return {write:async d=>{ got.d=d; }, close:async()=>{ got.closed=true; }}; }});
          let msg=''; const ok=await __T.saveFile('prueba.svg','<svg/>','image/svg+xml',t=>msg=t);
          window.showSaveFilePicker=async()=>{ throw new DOMException('x','AbortError'); }; let msg2=''; const ok2=await __T.saveFile('b.png',new Blob(['x']),'image/png',t=>msg2=t);
          delete window.showSaveFilePicker; return [ok, msg, !!got.closed, got.d && got.d.size, ok2, msg2]; }""")
        check('«Guardar» usa la ventana «Guardar como» (y cancelar no guarda)', r[0] and r[1] == 'Guardado: prueba.svg' and r[2] and r[3] == 6 and r[4] is False and 'cancelado' in r[5], r)
        # proyecto en carpeta (con una carpeta de mentira en memoria): guardar, abrir, y abrir el archivo suelto en el navegador
        await clear(); await ev("()=>__T.edPane('add')")
        await ev(PNG_JS, [300, 200, "g.fillStyle='#e9c46a'; g.fillRect(0,0,300,200); g.fillStyle='#1f4e5f'; g.fillRect(50,50,100,60);", 'edFile'])
        await pg.wait_for_timeout(600); await add('[data-shape=star]')
        FAKE = """window.__fake=(files)=>{ const mk=pre=>({kind:'directory',name:pre||'carpeta',path:'/x/'+(pre||'carpeta'),
            async getDirectoryHandle(n){ return mk(pre?pre+'/'+n:n); },
            async getFileHandle(n,o){ const p=pre?pre+'/'+n:n; if(!(o&&o.create)&&!files[p]) throw new DOMException('no','NotFoundError');
              return {kind:'file',name:n, async getFile(){ return new File([files[p]],n,{lastModified:Date.now()}); },
                async createWritable(){ const parts=[]; return {write:async d=>{ parts.push(d); }, close:async()=>{ files[p]=new Blob(parts); }}; }}; },
            async *entries(){ for(const p of Object.keys(files)){ const rel=pre ? (p.startsWith(pre+'/')?p.slice(pre.length+1):null) : p; if(rel && !rel.includes('/')) yield [rel, await this.getFileHandle(rel)]; } } });
          return mk(''); };"""
        await ev("()=>{" + FAKE + "}")
        r = await ev("""async()=>{ const T=__T, files={}; window.__files=files; T.edFlush(); T.ED.name='prueba'; const d=__fake(files); T['(v=>edDir=v)'](d); await T.edSaveToDir(); return Object.keys(files).sort(); }""")
        check('guardar en carpeta: el proyecto y su imagen en imagenes/', len(r) == 2 and r[0].startswith('imagenes/imagen-') and r[1] == 'prueba.krafsti', r)
        r = await ev("""async()=>{ const T=__T; T.ED.layers.length=0; T['(v=>edDirty=v)'](false); const res=await T.edOpenFromDir(__fake(window.__files));
          const I=T.ED.layers.find(L=>L.type==='img'), c=I && T.EDSRC.get(I.src); return [T.ED.layers.length, c ? c.width : 0, res.missing.length, !!T.edDir]; }""")
        check('abrir carpeta: vuelven las capas con su imagen', r == [2, 300, 0, True], r)
        r = await ev("""async()=>{ const T=__T, t=await window.__files['prueba.krafsti'].text(); T.ED.layers.length=0; let err='';
          try{ await T.edLoadProject(t,null); }catch(e){ err=e.message; } return [err, T.ED.layers.length]; }""")
        check('«Abrir archivo…» con un proyecto de carpeta avisa (no lo abre vacío)', 'Abrir una carpeta' in r[0] and r[1] == 0, r)
        # el trabajo de Vectorizar
        await pg.click('#tabVec'); await ev("()=>vecPane('mode')"); await pg.click('label[for=m-ill]')
        await ev(PNG_JS, [400, 300, "g.fillStyle='#fff'; g.fillRect(0,0,400,300); g.fillStyle='#d94f30'; g.beginPath(); g.arc(200,150,100,0,7); g.fill(); g.fillStyle='#1f4e5f'; g.fillRect(40,40,80,60); g.fillStyle='#e9c46a'; g.fillRect(260,200,90,60);", 'file'])
        await pg.wait_for_timeout(2500)
        await ev("()=>{ const e=document.getElementById('iColors'); e.value=6; e.dispatchEvent(new Event('input')); }"); await pg.wait_for_timeout(1500)
        r0 = await ev("""()=>{ const S=__T.S; S.groups=[{id:1,name:'Fondo'},{id:2,name:'Dibujo'}]; S.gseq=2; S.grpOf=S.trace.layers.map((_,i)=>i%2?2:1); S.include=S.include.map((v,i)=>i!==1&&v);
          S.stOff={'g2':0.5}; S.hgt={'g1':40}; document.getElementById('stMin').value=1.3; document.getElementById('wmm').value=123;
          return {n:S.trace.layers.length, tones:S.trace.layers.map(L=>L.hex).join(), grp:S.grpOf.join(), inc:S.include.join()}; }""")
        work = await ev("()=>__T.vecWorkJSON()")
        await ev("()=>{ document.getElementById('iColors').value=16; __T.loadSrc(__T.makeSample(),'ejemplo'); }"); await pg.click('label[for=m-fill]'); await pg.wait_for_timeout(2000)
        await ev("async(t)=>{ await __T.vecLoadWork(JSON.parse(t)); }", work); await pg.wait_for_timeout(500)
        r1 = await ev("""()=>{ const S=__T.S; return {n:S.trace.layers.length, tones:S.trace.layers.map(L=>L.hex).join(), grp:S.grpOf.join(), inc:S.include.join(),
          mode:document.querySelector('input[name=mode]:checked').value, k:document.getElementById('iColors').value, out:document.getElementById('iColorsOut').textContent,
          names:S.groups.map(g=>g.name).join(), stOff:S.stOff.g2, hgt:S.hgt.g1, stMin:document.getElementById('stMin').value, w:document.getElementById('wmm').value}; }""")
        check('trabajo de Vectorizar: vuelven tonos, grupos y lo incluido', r1['tones'] == r0['tones'] and r1['grp'] == r0['grp'] and r1['inc'] == r0['inc'] and r1['names'] == 'Fondo,Dibujo', (r0, r1))
        check('trabajo de Vectorizar: vuelven el modo y los ajustes', r1['mode'] == 'illus' and r1['k'] == '6' and r1['out'] == '6' and r1['stOff'] == 0.5 and r1['hgt'] == 40 and r1['stMin'] == '1.3' and r1['w'] == '123', r1)
        # asistentes (MCP): las herramientas de Componer, sin la aplicación (las de guardar en disco se prueban en ella)
        await pg.click('#tabEd'); await clear()
        M = lambda n, a={}: ev("async([n,a])=>{ const r=await window.__krafstiMCP.llamar(n,a); return {e:!!r.isError, t:(r.content||[]).map(c=>c.type==='text'?c.text:c.type).join('|')}; }", [n, a])
        r = await M('nuevo_diseno', {'forma': 'circular', 'diametro_mm': 40, 'descartar_cambios': True})
        check('asistente: lienzo circular de 40 mm', not r['e'] and await T("()=>__T.ED.shape==='circle' && Math.abs(__T.ED.W*25.4/__T.ED.ppi-40)<0.1"), r['t'])
        await M('anadir_forma', {'tipo': 'circulo', 'ancho_mm': 40, 'relleno': '#f2e6cf'})
        r = await M('anadir_texto', {'texto': 'Lucía', 'fuente': 'Pacifico', 'alto_mm': 7, 'alrededor_del_circulo': 'arriba'})
        check('asistente: texto alrededor del círculo', not r['e'] and await T("()=>{ const L=__T.ED.layers.find(L=>L.type==='text'); return L && L.ring && L.ring.pos==='top' && L.t.font==='Pacifico'; }"), r['t'][:120])
        await M('anadir_forma', {'tipo': 'circulo', 'ancho_mm': 4, 'x_mm': 20, 'y_mm': 4})
        ids = await T("()=>__T.ED.layers.filter(L=>L.type==='shape').map(L=>L.id)")
        r = await M('combinar_formas', {'ids': ids, 'operacion': 'restar'})
        check('asistente: restar (agujero del llavero)', not r['e'] and await T("()=>{ const L=__T.ED.layers.find(L=>L.bname==='Resta'); return L && (L.p.more||[]).length==1; }"), r['t'][:120])
        n0 = await T("()=>__T.ED.layers.length")
        r = await M('anadir_texto', {'texto': 'x', 'fuente': 'Comic Sans'})
        check('asistente: un error no deja nada a medias', r['e'] and 'Comic Sans' in r['t'] and await T("()=>__T.ED.layers.length") == n0)
        r = await M('nuevo_diseno', {})
        check('asistente: no borra el trabajo sin permiso', r['e'] and 'descartar_cambios' in r['t'])
        r = await M('captura', {'ancho_px': 300})
        check('asistente: captura del diseño', r['t'].startswith('image|'), r['t'][:60])
        r = await M('ver_diseno')
        d = json.loads(r['t'])
        check('asistente: ver_diseno', len(d['capas_de_abajo_arriba']) == 2 and d['lienzo']['forma'] == 'circular', [c['id'] for c in d['capas_de_abajo_arriba']])
        r = await M('deshacer', {'veces': 1})
        check('asistente: deshacer', not r['e'] and await T("()=>__T.ED.layers.length") == 3, r['t'])
        # (1.35) la resolución va dentro del PNG y del JPG
        r = await ev("""async()=>{ const T=__T; T.ED.ppi=300; const out={};
          const p=new Uint8Array(await (await T.edBlob('png')).arrayBuffer()); let i=8, n=0, ppm=0, ok=true;
          while(i<p.length){ const dv=new DataView(p.buffer,i), len=dv.getUint32(0), ty=String.fromCharCode(...p.subarray(i+4,i+8));
            if(ty==='pHYs'){ n++; ppm=new DataView(p.buffer,i+8).getUint32(0); const c=T.crc32(p.subarray(i+4,i+8+len)); ok=c===new DataView(p.buffer,i+8+len).getUint32(0); }
            if(ty==='IEND') break; i+=12+len; }
          const j=new Uint8Array(await (await T.edBlob('jpg')).arrayBuffer());
          const img=await createImageBitmap(await T.edBlob('png'));
          return [n, ppm, ok, j[13], (j[14]<<8)|j[15], img.width===T.ED.W]; }""")
        check('PNG y JPG llevan dentro los 300 ppp', r == [1, 11811, True, 1, 300, True], r)
        await clear()

        print('1.36: pestañas, fusión de capas, quitar la selección y fondo')
        await clear()
        r = await ev("()=>[[...document.querySelectorAll('.mtabs .mtab')].map(b=>b.id).join(), document.getElementById('pageEd').hidden, document.getElementById('tabConv').firstChild.textContent.trim()]")
        check('empieza en Componer; orden Componer, Vectorizar, Retocar, Convertir', r == ['tabEd,tabVec,tabBg,tabConv', False, 'Convertir'], r)
        M = lambda n, a={}: ev("async([n,a])=>{ const r=await window.__krafstiMCP.llamar(n,a); return {e:!!r.isError, t:(r.content||[]).map(c=>c.type==='text'?c.text:c.type).join('|')}; }", [n, a])
        await M('nuevo_diseno', {'ancho_mm': 20, 'alto_mm': 20, 'descartar_cambios': True})
        PX = """(x,y)=>{ const c=__T.edRender(false), d=c.getContext('2d').getImageData(Math.round(x*c.width),Math.round(y*c.height),1,1).data; return [d[0],d[1],d[2],d[3]]; }"""
        await M('anadir_forma', {'tipo': 'rectangulo', 'ancho_mm': 20, 'alto_mm': 20, 'relleno': '#3366cc'})
        await M('anadir_forma', {'tipo': 'rectangulo', 'ancho_mm': 10, 'alto_mm': 20, 'x_mm': 5, 'relleno': '#ff8000'})
        top = await T("()=>__T.ED.layers[__T.ED.layers.length-1].id")
        res = {}
        for modo, nombre in [('multiplicar', 'multiply'), ('trama', 'screen'), ('restar', 'subtract'), ('Luz focal', 'pin-light'), ('color más oscuro', 'darker-color')]:
            r = await M('cambiar_capa', {'id': top, 'modo_fusion': modo})
            res[nombre] = await ev("(f)=>eval(f)(0.25,0.5)", PX)
        # azul 33,66,cc (51,102,204) y naranja ff,80,00 (255,128,0)
        ok = (res['multiply'][:3] == [51, 51, 0] and res['screen'][:3] == [255, 179, 204] and res['subtract'][:3] == [0, 0, 204]
              and res['pin-light'][:3] == [255, 102, 0] and res['darker-color'][:3] == [51, 102, 204])
        check('modos de fusión (Multiplicar, Trama, Restar, Luz focal, Color más oscuro)', ok, res)
        r = await ev("(f)=>eval(f)(0.75,0.5)", PX)
        check('la fusión no toca lo que la capa no cubre', r[:3] == [51, 102, 204], r)
        await T("()=>{ const s=document.querySelector('#eis-bm'); s.click(); return 1; }")
        await ev("(id)=>{ __T.ED.sel=id; __T.edSelChanged(); __T.edPane('img'); }", top)
        r = await ev("()=>[document.getElementById('edImgBlend').hidden, document.getElementById('edBm').value, document.getElementById('edBm').options.length]")
        check('pestaña Imagen › Fusión con los 27 modos', r == [False, 'darker-color', 27], r)
        r = await ev("async()=>{ const s=await __T.edBuildSvg(); return [/mix-blend-mode/.test(s.svg), s.notes.some(n=>/no existe en SVG/.test(n))]; }")
        check('SVG: el modo que no existe en SVG avisa', r == [False, True], r)
        await M('cambiar_capa', {'id': top, 'modo_fusion': 'multiply'})
        r = await ev("async()=>{ const s=await __T.edBuildSvg(); return /mix-blend-mode:multiply/.test(s.svg); }")
        check('SVG: Multiplicar va como mix-blend-mode', r is True)
        await ev("()=>{ __T.ED.selection={pts:[[{x:1,y:1},{x:50,y:1},{x:50,y:50}]],inv:false,feather:0}; __T.edSyncSel(); }")
        b1 = await ev("()=>!document.getElementById('edDeselBtn').hidden")
        await pg.keyboard.press('Escape'); await pg.keyboard.press('Escape'); await pg.keyboard.press('Escape')
        await ev("()=>{ __T.ED.selection={pts:[[{x:1,y:1},{x:50,y:1},{x:50,y:50}]],inv:false,feather:0}; __T.edSyncSel(); }")
        await pg.click('#edDeselBtn')
        r = await ev("()=>[!__T.ED.selection, document.getElementById('edDeselBtn').hidden]")
        check('«Quitar selección» aparece con una selección y la quita', b1 and r == [True, True], [b1, r])
        await pg.click('[data-pane=add]'); await pg.click('#edFondoBtn')
        r = await ev("()=>{ const F=__T.ED.layers.find(L=>L.fondo); return [!!F, __T.ED.layers.filter(L=>!L.tz)[0]===F, __T.edName(F), F.lock]; }")
        check('«Fondo» crea una capa al final de todo', r == [True, True, 'Fondo', True], r)
        await M('cambiar_lienzo', {'forma': 'circular', 'diametro_mm': 30})
        r = await ev("()=>{ const F=__T.ED.layers.find(L=>L.fondo); __T.edSrc(F); return [F.sh.kind, F.sh.w===__T.ED.W, F.x===__T.ED.W/2]; }")
        check('el fondo sigue al lienzo (también redondo)', r == ['ellipse', True, True], r)
        r = await M('anadir_fondo', {'color': '#f2e6cf', 'degradado_hasta': '#d94f30'})
        check('asistente: anadir_fondo con degradado', not r['e'] and await T("()=>__T.ED.layers.filter(L=>L.fondo).length===1 && __T.ED.layers.find(L=>L.fondo).sh.fill.t==='linear'"), r['t'])
        await clear()

        print('1.37: Retocar (suavizar, limpiar el color del borde, pincel blando, lazo, rango de color, máscara)')
        await pg.click('#tabBg')
        # una pieza beige con un filo blanco de 1 px (lo que quedó de un fondo blanco) y un pelillo suelto de 1 px
        await ev(PNG_JS, [200, 200, """g.fillStyle='#fff'; g.beginPath(); g.arc(100,100,61,0,7); g.fill(); g.fillStyle='#c8a878'; g.beginPath(); g.arc(100,100,60,0,7); g.fill();
            g.fillStyle='#fff'; g.fillRect(160,99,25,1);""", 'bgFile'])
        await pg.wait_for_timeout(900)
        A = "([x,y])=>{ const o=__T.BG.out, j=(y*__T.BG.W+x)*4; return [o[j],o[j+1],o[j+2],o[j+3]]; }"
        edge0 = await ev(A, [100, 39])
        await ev("()=>{ const e=document.getElementById('bgDeconW'); e.value=2; e.dispatchEvent(new Event('input')); }"); await pg.wait_for_timeout(400)
        edge1 = await ev(A, [100, 39])
        check('«Limpiar el color del borde» quita el filo blanco', edge0[0] > 235 and edge0[3] > 0 and abs(edge1[0]-200) < 12 and abs(edge1[2]-120) < 15, [edge0, edge1])
        sp0 = await ev(A, [175, 99])
        await ev("()=>{ const e=document.getElementById('bgSmooth'); e.value=3; e.dispatchEvent(new Event('input')); }"); await pg.wait_for_timeout(400)
        sp1 = await ev(A, [175, 99]); inner = await ev(A, [100, 100])
        check('«Suavizar el contorno» quita el pelillo suelto y deja la pieza', sp0[3] > 200 and sp1[3] == 0 and inner[3] == 255, [sp0, sp1, inner])
        await ev("()=>{ for(const id of ['bgSmooth','bgDeconW']){ const e=document.getElementById(id); e.value=0; e.dispatchEvent(new Event('input')); } }")
        # pincel blando: en el centro quita del todo, hacia el borde deja medio
        await pg.click('label[for=bt-brush]')
        r = await ev("""()=>{ const T=__T, BG=T.BG; document.getElementById('bgHard').value=0; document.getElementById('bgSize').value=40;
            T.bgPush(); BG.stroke={x:100,y:100,cov:new Uint8Array(BG.W*BG.H),base:BG.undo[BG.undo.length-1].k,rm:true}; T.bgDab(100,100,20); T.bgEndStroke();
            const K=BG.keep; return [K[100*BG.W+100], K[100*BG.W+112], K[100*BG.W+125]]; }""")
        check('pincel con dureza 0: quita poco a poco hacia el borde', r[0] == 0 and 0 < r[1] < 255 and r[2] == 255, r)
        a = await ev(A, [112, 100])
        check('lo medio quitado sale medio transparente', 0 < a[3] < 255, a)
        await ev("()=>__T.bgUndo()")
        # lazo
        await pg.click('label[for=bt-lasso]')
        r = await ev("""()=>{ const T=__T; T.bgLs.pts=[{x:60,y:60},{x:100,y:60},{x:100,y:100},{x:60,y:100}]; T.bgLassoClose();
            const K=T.BG.keep, W=T.BG.W; return [K[80*W+80], K[120*W+120]]; }""")
        check('el lazo quita lo de dentro', r == [0, 255], r)
        await ev("()=>{ document.getElementById('bgLassoOut').checked=true; const T=__T; T.bgLs.pts=[{x:110,y:110},{x:150,y:110},{x:150,y:150},{x:110,y:150}]; T.bgLassoClose(); document.getElementById('bgLassoOut').checked=false; }")
        r = await ev("()=>{ const K=__T.BG.keep, W=__T.BG.W; return [K[120*W+120], K[100*W+40]]; }")
        check('el lazo por fuera deja solo lo de dentro', r == [255, 0], r)
        await ev("()=>{ __T.bgUndo(); __T.bgUndo(); }")
        # rango de color
        await pg.click('label[for=bt-range]')
        r = await ev("""()=>{ const T=__T; T.bgRangePick(100,100,false); const S=T.BG.rsel, W=T.BG.W;
            const shown=!document.getElementById('bgRangeBtns').hidden; T.bgRangeDo(false); const K=T.BG.keep; return [S[100*W+100], S[5*W+5], shown, K[100*W+100]]; }""")
        check('rango de color: elige el beige en toda la imagen y lo quita', r == [255, 0, True, 0], r)
        await ev("()=>__T.bgUndo()")
        await pg.click('#bgViews [data-bv=mask]')
        r = await ev("()=>{ const d=document.getElementById('bgCanvas').getContext('2d').getImageData(100,100,1,1).data, e=document.getElementById('bgCanvas').getContext('2d').getImageData(3,3,1,1).data; return [d[0],d[1],d[2],e[0],e[3]]; }")
        check('vista «Máscara»: blanco lo que queda, negro lo quitado', r == [255, 255, 255, 0, 255], r)
        await pg.click('#bgViews [data-bv=res]'); await pg.click('label[for=bt-wand]')

        print('1.42: pintar en Retocar (pincel, lápiz, dedo, desenfocar, clonar, bote, zona de trabajo)')
        await ev(PNG_JS, [200, 200, "g.fillStyle='#d94f30'; g.fillRect(0,0,100,200); g.fillStyle='#3f6fb3'; g.fillRect(100,0,100,200);", 'bgFile'])
        await pg.wait_for_timeout(900)
        XY = "([x,y])=>{ const r=document.getElementById('bgBed').getBoundingClientRect(), B=__T.BG; return [r.left+B.tx+x*B.s, r.top+B.ty+y*B.s]; }"
        async def drag(pts, mods=()):
            for m in mods: await pg.keyboard.down(m)
            q = await ev(XY, pts[0]); await pg.mouse.move(*q); await pg.mouse.down()
            for pt in pts[1:]:
                q2 = await ev(XY, pt); await pg.mouse.move(*q2, steps=8)
            await pg.mouse.up()
            for m in mods: await pg.keyboard.up(m)
            await pg.wait_for_timeout(150)
        async def setv(i, v): await ev("([i,v])=>{ const e=document.getElementById(i); e.value=v; e.dispatchEvent(new Event('input')); }", [i, v])
        await pg.click('#pageBg .ptabs [data-pane=paint]')
        check('la pestaña «Pintar» elige el pincel de pintar', await T("()=>__T.bgTool()") == 'pbrush')
        await setv('bgPCol', '#00ff00'); await setv('bgPSize', 10); await setv('bgPHard', 100); await setv('bgPOp', 100)
        await drag([[20, 100], [80, 100]])
        a, bb = await ev(A, [50, 100]), await ev(A, [50, 130])
        check('el pincel pinta con el color elegido (y no toca lo de al lado)', a[:3] == [0, 255, 0] and bb[:3] == [217, 79, 48], [a, bb])
        await pg.click('#hUndo'); u = await ev(A, [50, 100]); await pg.click('#hRedo'); r2 = await ev(A, [50, 100]); await pg.click('#hUndo')
        check('Deshacer y Rehacer también con lo pintado', u[:3] == [217, 79, 48] and r2[:3] == [0, 255, 0], [u, r2])
        q = await ev(XY, [150, 50]); await pg.keyboard.down('Alt'); await pg.mouse.click(*q); await pg.keyboard.up('Alt')
        check('Alt+clic toma el color de la foto', await T("()=>document.getElementById('bgPCol').value") == '#3f6fb3')
        await pg.click('label[for=bt-pencil]'); await setv('bgPSize', 1)
        q = await ev(XY, [10.5, 10.5]); await pg.mouse.click(*q); await pg.wait_for_timeout(100)
        a, bb = await ev(A, [10, 10]), await ev(A, [11, 10])
        check('el lápiz pinta un solo píxel, sin suavizar', a[:3] == [63, 111, 179] and bb[:3] == [217, 79, 48], [a, bb])
        await pg.click('label[for=bt-fill]'); await setv('bgPCol', '#ffee00'); await setv('bgPTol', 20)
        q = await ev(XY, [150, 150]); await pg.mouse.click(*q); await pg.wait_for_timeout(150)
        a, bb = await ev(A, [190, 10]), await ev(A, [10, 190])
        check('el bote rellena la zona de ese color (y no la de al lado)', a[:3] == [255, 238, 0] and bb[:3] == [217, 79, 48], [a, bb])
        await pg.click('#hUndo')
        await pg.click('label[for=bt-clone]'); await setv('bgPSize', 16); await setv('bgPHard', 100)
        q = await ev(XY, [150, 100]); await pg.keyboard.down('Alt'); await pg.mouse.click(*q); await pg.keyboard.up('Alt')
        mark = await pg.is_visible('#bgCloneMark')
        await drag([[40, 60], [60, 60]])
        a = await ev(A, [50, 60])
        check('el tampón copia de donde se eligió con Alt+clic (y se ve la cruz)', mark and a[:3] == [63, 111, 179], [mark, a])
        await pg.click('#hUndo')
        await pg.click('label[for=bt-smudge]'); await setv('bgPSize', 30); await setv('bgPStr', 80)
        await drag([[150, 150], [60, 150]])
        a = await ev(A, [90, 150])
        check('el dedo arrastra el azul sobre el rojo', a[2] > 80 and a[0] < 210, a)
        await pg.click('#hUndo')
        await pg.click('label[for=bt-pblur]'); await setv('bgPSize', 30); await setv('bgPStr', 100)
        for _ in range(3): await drag([[100, 20], [100, 80]])
        a = await ev(A, [98, 50])
        check('desenfocar suaviza el paso del rojo al azul', 70 < a[2] < 170 and 90 < a[0] < 210, a)
        await pg.click('#hUndo'); await pg.click('#hUndo'); await pg.click('#hUndo')
        await pg.click('label[for=bt-pbrush]'); await setv('bgPCol', '#00ff00'); await setv('bgPSize', 10)
        await pg.click('#bgLimSet2')
        r = await T("()=>{ const T=__T; T.bgLs.pts=[{x:0,y:0},{x:60,y:0},{x:60,y:60},{x:0,y:60}]; T.bgLassoClose(); return [!!T.BG.lim, T.bgTool(), !document.getElementById('bgLimSvg').hidden]; }")
        await drag([[30, 30], [120, 30]])
        a, bb = await ev(A, [30, 30]), await ev(A, [100, 30])
        check('zona de trabajo: el pincel solo pinta dentro de lo rodeado con el lazo', r == [True, 'pbrush', True] and a[:3] == [0, 255, 0] and bb[:3] == [63, 111, 179], [r, a, bb])
        await pg.click('#bgLimClr2'); await pg.click('#hUndo')
        await T("()=>{ __T.BG.keep.fill(0); __T.bgProcess(); }")
        await drag([[40, 180], [60, 180]])
        a, bb = await ev(A, [50, 180]), await ev(A, [150, 180])
        check('lo pintado se ve aunque estuviera quitado', a[3] == 255 and a[:3] == [0, 255, 0] and bb[3] == 0, [a, bb])
        await pg.click('#bgViews [data-bv=src]')
        r = await ev("()=>Array.from(document.getElementById('bgCanvas').getContext('2d').getImageData(50,180,1,1).data)")
        check('la vista «Original» enseña la foto sin pintar', r[:3] == [217, 79, 48], r)
        await pg.click('#bgViews [data-bv=res]')
        r = await T("()=>[__T.bgPress({pointerType:'pen',pressure:0.3}), __T.bgPress({pointerType:'mouse',pressure:0.5})]")
        check('con tableta, la presión cambia el grosor; con ratón, no', r == [0.3, 1], r)
        await pg.click('#pageBg .ptabs [data-pane=tool]')
        check('al volver a «Herramienta» vuelve la herramienta de quitar', await T("()=>__T.bgTool()") == 'wand')
        await pg.click('#tabEd')

        print('Guía')
        await pg.click('#hGuide'); await pg.wait_for_timeout(150)
        n = await pg.locator('.guideitem').count()
        check('la guía tiene sus recetas', n >= 23, n)
        r = await T("()=>{ const W=document.getElementById('guideWelcome'); return {h:document.getElementById('guideH').textContent, w:!!W && W.getBoundingClientRect().height>40, li:W?W.querySelectorAll('li').length:0}; }")
        check('(1.47) al abrir la guía sale la bienvenida', r == {'h': 'Bienvenido a Krafsti Studio', 'w': True, 'li': 4}, r)
        r = await T("()=>{ const bad=[]; (window.__krGuia||[]).forEach(g=>g.s.forEach((s,i)=>{ [s.el,...(s.go||[])].forEach(q=>{ if(!document.querySelector(q)) bad.push(g.t+' #'+(i+1)+': '+q); }); })); return {n:(window.__krGuia||[]).length, bad}; }")
        check('(1.47) cada paso de cada receta señala un botón que existe', r['n'] == n and not r['bad'], r)
        okg = True
        for i in range(n):
            if i: await pg.click('#hGuide')
            await pg.locator('.guideitem').nth(i).click(); await pg.wait_for_timeout(100)
            k = int((await pg.text_content('#guideStep')).split()[-1])
            for _ in range(k): await pg.click('#guideNext'); await pg.wait_for_timeout(60)
            okg = okg and await pg.is_hidden('#guideCard')
        check('se recorren todas las guías de principio a fin', okg)

        print('1.39: base alrededor, láser + eufyMake e importar dibujos')
        await pg.click('#tabEd'); await clear()
        await T("()=>{ const T=__T; T.ED.W=Math.round(150*300/25.4); T.ED.H=Math.round(100*300/25.4); T.ED.ppi=300; T.edSyncCanvasUI(); T.edFit(); }")
        await add('#edAddText'); await pg.fill('#edText', 'Feliz\nNavidad'); await pg.wait_for_timeout(300)
        await T("()=>{ const L=__T.edSelL(); L.t.font='Fredoka'; L.t.size=300; L.t.bold=true; __T.EDC.clear(); }")
        await add('[data-shape=star]'); await T("()=>{ const L=__T.edSelL(); L.x=__T.ED.W*0.82; L.y=__T.ED.H*0.5; L.sh.w=L.sh.h=320; }")
        await T("()=>{ __T.ED.sel=null; __T.ED.msel.clear(); __T.edSelChanged(); }")
        await add('#edBaseBtn'); await pg.wait_for_timeout(1500)
        r = await T("()=>{ const L=__T.ED.layers, B=L.find(x=>x.base); return {n:L.length, idx:L.indexOf(B), cut:!!(B&&B.cut), more:(B&&B.p.more||[]).length}; }")
        check('«Base alrededor» crea la pieza detrás, sin huecos, como línea de corte', r == {'n': 3, 'idx': 0, 'cut': True, 'more': 0}, f"{r} · {await toast()}")
        await T("()=>{ __T.ED.sel=null; __T.ED.msel.clear(); __T.edSelChanged(); __T.edPane('add'); }"); await pg.click('label[for=ebh-two]'); await pg.click('#edBaseBtn'); await pg.wait_for_timeout(1500)
        r = await T("()=>{ const L=__T.ED.layers, B=L.filter(x=>x.base); return {bases:B.length, agujeros:(B[0].p.more||[]).length}; }")
        check('se rehace con dos agujeros para colgar (una sola base)', r == {'bases': 1, 'agujeros': 2}, r)
        await shot('base_alrededor')
        await T("()=>{ const B=__T.ED.layers.find(x=>x.base); __T.ED.sel=B.id; __T.edSelChanged(); __T.edPane('layer'); }")
        check('en Capa se ve la casilla ✂ línea de corte, marcada', await pg.is_visible('#edCutWrap') and await pg.is_checked('#edCutChk'))
        r = await T("""async()=>{ const o=await __T.edPairBuild(); const vb=/viewBox="0 0 ([\\d.]+) ([\\d.]+)"/.exec(o.svg); const im=await createImageBitmap(o.png), W=im.width, H=im.height;
            const c=document.createElement('canvas'); c.width=W; c.height=H; const g=c.getContext('2d'); g.drawImage(im,0,0); const P=g.getImageData(0,0,W,H).data;
            const u=URL.createObjectURL(new Blob([o.svg.replace('fill="none" stroke="#ff0000"','fill="#000" stroke="none"')],{type:'image/svg+xml'})); const sv=new Image(); sv.src=u; await sv.decode();
            const c2=document.createElement('canvas'); c2.width=W; c2.height=H; const g2=c2.getContext('2d'); g2.drawImage(sv,0,0,W,H); const S=g2.getImageData(0,0,W,H).data;
            let inN=0,inC=0; for(let i=0;i<W*H;i+=7){ if(S[i*4+3]>250){ inN++; if(P[i*4+3]>250) inC++; } }
            return {svg:[+vb[1],+vb[2]], png:[W,H], cubre:+(inC/inN*100).toFixed(1), dpi:/pHYs/.test(await o.png.slice(0,200).text())}; }""")
        check('láser + eufyMake: SVG de corte y PNG del mismo tamaño, el color cubre toda la pieza', abs(r['svg'][0]-r['png'][0]) <= 1 and abs(r['svg'][1]-r['png'][1]) <= 1 and r['cubre'] > 99.5 and r['dpi'], r)
        await T("()=>{ document.getElementById('edPairN').value=6; }")
        r = await T("async()=>{ const o=await __T.edPairBuild(); return {cortes:(o.svg.match(/<path /g)||[]).length, d:o.dims}; }")
        check('con 6 copias, las dos hojas en cuadrícula de 3 × 2', r['cortes'] == 6 and r['d']['cols'] == 3 and r['d']['rows'] == 2, r)
        await T("()=>{ document.getElementById('edPairN').value=1; }")
        await clear(); await T("()=>__T.edPane('add')")
        await pg.set_input_files('#edVecFile', str(FIX / 'adorno.svg')); await pg.wait_for_timeout(1500)
        r = await T("()=>{ const L=__T.ED.layers; let x0=1e9,y0=1e9,x1=-1e9,y1=-1e9; L.forEach(A=>{ const b=__T.edInkBox(A); x0=Math.min(x0,b.x0); y0=Math.min(y0,b.y0); x1=Math.max(x1,b.x1); y1=Math.max(y1,b.y1); }); return {n:L.length, cadena:new Set(L.map(x=>x.fold||'')).size, sueltas:L.filter(x=>!x.fold).length, colores:[...new Set(L.filter(x=>x.p.fill.t!=='none').map(x=>x.p.fill.c1))].sort(), mm:[Math.round((x1-x0)*25.4/__T.ED.ppi), Math.round((y1-y0)*25.4/__T.ED.ppi)]}; }")
        check('importa un SVG como formas editables, en una carpeta, con sus colores y su medida', r['n'] == 6 and r['cadena'] == 1 and r['sueltas'] == 0 and r['colores'] == ['#2e7d32', '#795548', '#c62828', '#f9a825'] and r['mm'] == [44, 77], r)
        await clear(); dlg = lambda d: asyncio.ensure_future(d.accept()); pg.on('dialog', dlg)
        await pg.set_input_files('#edVecFile', str(FIX / 'adorno.pdf'))
        await pg.wait_for_selector('#pdfDlg[open]', timeout=60000); check('(1.71) un PDF de una página con textos pregunta, con «dibujo editable» marcado', await pg.is_checked('#pdf-vec')); await pg.click('#pdfOk')
        await pg.wait_for_function("/traído|No se pudo/.test(document.getElementById('edToast').textContent)", timeout=60000)
        r = await T("()=>{ const L=__T.ED.layers; return {n:L.length, colores:[...new Set(L.filter(x=>x.p.fill.t!=='none').map(x=>x.p.fill.c1))].sort()}; }")
        check('importa un PDF (descarga el lector una vez) y aplica sus recortes', r['n'] == 6 and r['colores'] == ['#2e7d32', '#795548', '#c62828', '#f9a825'] and sorted(set(PDF_PEDIDOS)) == ['pdf.min.js', 'pdf.worker.min.js'], f"{r} · {PDF_PEDIDOS} · {await toast()}")
        await clear(); n0 = len(PDF_PEDIDOS)
        await pg.set_input_files('#edVecFile', files=[{'name': 'adorno.ai', 'mimeType': 'application/postscript', 'buffer': (FIX / 'adorno.pdf').read_bytes()}]); await pg.wait_for_selector('#pdfDlg[open]'); await pg.click('#pdfOk'); await pg.wait_for_timeout(2500)
        check('un .ai (compatible con PDF) entra igual, sin volver a descargar', len(await T("()=>__T.ED.layers")) == 6 and len(PDF_PEDIDOS) == n0, await toast())
        await pg.set_input_files('#edVecFile', files=[{'name': 'viejo.ai', 'mimeType': 'application/postscript', 'buffer': b'%!PS-Adobe-3.0 EPSF-3.0\n'}]); await pg.wait_for_timeout(800)
        check('un .ai antiguo avisa de cómo guardarlo', 'antiguo' in await toast(), await toast())
        pg.remove_listener('dialog', dlg); await clear()

        print('1.40: encadenadas, suavizar, convertir y paquete .zip')
        await clear(); dlg2 = lambda d: asyncio.ensure_future(d.accept()); pg.on('dialog', dlg2)
        await add('[data-shape=rect]'); await T("()=>{ const L=__T.edSelL(); L.x=700; L.y=1000; L.sh.w=300; L.sh.h=200; }")
        await add('[data-shape=ellipse]'); await T("()=>{ const L=__T.edSelL(); L.x=1200; L.y=1000; L.sh.w=L.sh.h=200; }")
        await T("()=>{ const L=__T.ED.layers; L[0].chain=L[1].chain=77; __T.ED.sel=L[0].id; __T.ED.msel.clear(); __T.edSelChanged(); __T.edDraw(); }")
        async def drag_handle(kind, dx, dy):
            h = await ev("(k)=>{ const L=__T.edSelL(), hs=__T.edHandles(L), r=document.getElementById('edBed').getBoundingClientRect(), q= k==='rot'?hs.rot:hs.c[2]; return [r.left+q.x, r.top+q.y]; }", kind)
            await pg.mouse.move(h[0], h[1]); await pg.mouse.down(); await pg.mouse.move(h[0]+dx/2, h[1]+dy/2, steps=4); await pg.mouse.move(h[0]+dx, h[1]+dy, steps=4); await pg.mouse.up(); await pg.wait_for_timeout(150)
        await drag_handle('scale', 60, 40)
        r = await T("()=>{ const [A,B]=__T.ED.layers; return {fA:A.sh.w/300, dist:Math.hypot(B.x-A.x,B.y-A.y)/500, sB:B.s, wB:B.sh.w}; }")
        check('encadenadas: al agrandar una, la otra crece igual y se aleja en proporción', r['fA'] > 1.05 and abs(r['dist']-r['fA']) < 0.03 and abs(r['sB']-r['fA']) < 0.03, r)
        await drag_handle('rot', 120, 0)
        r = await T("()=>{ const [A,B]=__T.ED.layers; const ang=Math.atan2(B.y-A.y,B.x-A.x)*180/Math.PI; return {rotA:A.rot, rotB:B.rot, ang:Math.round(ang*10)/10}; }")
        check('encadenadas: al girar una, la otra gira igual alrededor de ella', abs(r['rotA']) > 3 and abs(r['rotB']-r['rotA']) < 0.2 and abs(r['ang']-r['rotA']) < 0.5, r)
        # (1.44) «Solo mover juntas»: agrandar y girar cambian solo la capa que se toca; mover, todas
        await T("()=>__T.edPane('layer')")
        shown = await pg.is_visible('#edChainBox')
        await pg.click('label[for=ecm-move]')
        r0 = await T("()=>{ const [A,B]=__T.ED.layers; return {chainMove:[!!A.chainMove,!!B.chainMove], sB:B.s, rotB:B.rot, xB:B.x, yB:B.y, wA:A.sh.w, rotA:A.rot}; }")
        await drag_handle('scale', 50, 30); await drag_handle('rot', 0, 120)
        r1 = await T("()=>{ const [A,B]=__T.ED.layers; return {sB:B.s, rotB:B.rot, xB:B.x, yB:B.y, wA:A.sh.w, rotA:A.rot}; }")
        check('«Solo mover juntas»: agrandar y girar una no toca la otra', shown and r0['chainMove'] == [True, True] and r1['wA'] > r0['wA']*1.05 and abs(r1['rotA']-r0['rotA']) > 3
              and r1['sB'] == r0['sB'] and r1['rotB'] == r0['rotB'] and (r1['xB'], r1['yB']) == (r0['xB'], r0['yB']), [r0, r1])
        await T("()=>{ const A=__T.ED.layers[0]; __T.ED.sel=A.id; __T.edSelChanged(); }")
        bx = await T("()=>__T.ED.layers[1].x")
        await pg.keyboard.press('ArrowRight')
        check('…pero al moverla, la otra se mueve con ella', await T("()=>__T.ED.layers[1].x") > bx)
        await pg.click('label[for=ecm-all]')
        check('volver a «Mover, agrandar y girar juntas»', await T("()=>__T.ED.layers.every(L=>!L.chainMove)"))
        # (1.45) «Ajustar solo esta (un momento)»: parpadea; mover, agrandar o girar solo esa; al volver a pulsarlo, juntas otra vez
        await pg.click('label[for=ecm-solo]')
        anim = await ev("()=>getComputedStyle(document.querySelector('label[for=ecm-solo]')).animationName")
        r0 = await T("()=>{ const [A,B]=__T.ED.layers; return {xA:A.x, xB:B.x, sB:B.s, wA:A.sh.w}; }")
        await pg.keyboard.press('ArrowRight'); await pg.keyboard.press('ArrowRight')
        await drag_handle('scale', 40, 20)
        r1 = await T("()=>{ const [A,B]=__T.ED.layers; return {xA:A.x, xB:B.x, sB:B.s, wA:A.sh.w, solo:__T.ED.chainSolo===A.chain}; }")
        check('«Ajustar solo esta» parpadea y mueve y agranda solo esa capa', anim == 'edsoloblink' and r1['solo'] and r1['xA'] != r0['xA'] and r1['xB'] == r0['xB'] and r1['sB'] == r0['sB'] and r1['wA'] > r0['wA'], [anim, r0, r1])
        await pg.click('label[for=ecm-solo]')
        bx = await T("()=>__T.ED.layers[1].x"); await pg.keyboard.press('ArrowRight')
        r2 = await T("()=>[__T.ED.chainSolo||null, document.getElementById('ecm-all').checked, __T.ED.layers[1].x]")
        check('…y al volver a pulsarlo deja de parpadear y vuelven a ir juntas', r2[0] is None and r2[1] and r2[2] > bx, [r2, bx])
        await clear()
        await T("()=>{ const T=__T, q=(x,y)=>({x,y,ix:0,iy:0,ox:0,oy:0,smooth:false}); T.ED.layers.push({id:++T.ED.seq,type:'path',x:1000,y:1000,s:1,rot:0,fh:false,fv:false,op:100,vis:true,lock:false,p:{pts:[q(-300,-300),q(300,-300),q(300,300),q(-300,300)],closed:true,fill:{t:'solid',c1:'#3fb3ac',c2:'#f2a541',c3:'#1f4e5f',three:false,ang:0},sw:0,sc:'#1c1a17'}}); T.ED.sel=T.ED.seq; T.edSelChanged(); T.edPane('layer'); }")
        await pg.click('#edSmoothBtn'); await pg.wait_for_timeout(200)
        r = await T("""()=>{ const L=__T.edSelL(), P=L.p.pts, c=(a,b,t)=>{ const u=1-t; return [u*u*u*a.x+3*u*u*t*(a.x+a.ox)+3*u*t*t*(b.x+b.ix)+t*t*t*b.x, u*u*u*a.y+3*u*u*t*(a.y+a.oy)+3*u*t*t*(b.y+b.iy)+t*t*t*b.y]; };
            const m=c(P[0],P[1],0.5), rr=Math.hypot(m[0],m[1]); return {r:Math.round(rr), radio:Math.round(Math.hypot(300,300)), suave:P.every(q=>q.smooth && Math.hypot(q.ox,q.oy)>100)}; }""")
        check('«Suavizar puntos»: un cuadrado de 4 puntos se vuelve casi un círculo', r['suave'] and abs(r['r']-r['radio'])/r['radio'] < 0.03, r)
        await pg.click('#edCornerBtn'); await pg.wait_for_timeout(150)
        check('«Esquinas rectas» lo devuelve a cuadrado', await T("()=>__T.edSelL().p.pts.every(q=>!q.smooth && !q.ox && !q.ix)"))
        await clear(); await T("()=>__T.edPane('add')")
        await ev(PNG_JS, [400, 300, "g.fillStyle='#d94f30'; g.beginPath(); g.arc(200,150,100,0,7); g.fill(); g.clearRect(185,135,30,30);", 'edFile']); await pg.wait_for_timeout(800)
        await T("()=>__T.edPane('layer')")
        check('en una imagen se ve «Convertir en trazo»', await pg.is_visible('#edImg2Path') and not await pg.is_visible('#edImg2Raster'))
        await pg.click('#edImg2Path'); await pg.click('#edToPathGo'); await pg.wait_for_timeout(1500)
        r = await T("()=>{ const L=__T.ED.layers; const A=L[0], b=__T.edInkBox(A); return {n:L.length, tipo:A.type, color:A.p&&A.p.fill.c1, huecos:(A.p&&A.p.more||[]).length, ancho:Math.round(b.x1-b.x0)}; }")
        check('imagen → trazo (silueta): un trazo con su color y su hueco, del tamaño de la figura', r['n'] == 1 and r['tipo'] == 'path' and r['huecos'] == 1 and r['color'] == '#d94f30' and abs(r['ancho']-200*(await T("()=>__T.ED.layers[0].s")))<8, r)
        await clear(); await T("()=>__T.edPane('add')")
        await ev(PNG_JS, [400, 300, "g.fillStyle='#d94f30'; g.fillRect(20,20,170,260); g.fillStyle='#1f4e5f'; g.fillRect(210,20,170,260);", 'edFile']); await pg.wait_for_timeout(800)
        await T("()=>__T.edPane('layer')"); await pg.click('#edImg2Path'); await pg.click('label[for=etp-col]'); await pg.fill('#edTPN', '2'); await pg.click('#edToPathGo'); await pg.wait_for_timeout(1500)
        r = await T("()=>{ const L=__T.ED.layers; return {n:L.length, cols:L.map(x=>x.p.fill.c1).sort(), cadena:new Set(L.map(x=>x.chain)).size}; }")
        check('imagen → trazo (por colores): un trazo por color, encadenados', r['n'] == 2 and r['cols'] == ['#1f4e5f', '#d94f30'] and r['cadena'] == 1, r)
        await clear(); await add('#edAddText'); await pg.fill('#edText', 'Hola'); await pg.wait_for_timeout(200)
        await pg.click('#edImg2Raster'); await pg.wait_for_timeout(300)
        check('texto → imagen', await T("()=>__T.edSelL().type") == 'img', await toast())
        # paquete .zip: guardar (con la ventana «Guardar como» simulada) y volver a abrir
        await clear(); await T("()=>__T.edPane('add')")
        await ev(PNG_JS, [300, 200, "g.fillStyle='#2a9d8f'; g.fillRect(0,0,300,200);", 'edFile']); await pg.wait_for_timeout(600)
        await add('#edAddText'); await pg.fill('#edText', 'Paquete'); await pg.wait_for_timeout(200)
        await T("()=>{ __T.ED.name='prueba zip'; __T.edPane('save'); window.__zip=null; window.showSaveFilePicker=async o=>({name:o.suggestedName, async createWritable(){ return {write:async d=>{ window.__zip={name:o.suggestedName,blob:d}; }, close:async()=>{}}; }}); }")
        await pg.click('#hSaveMore'); await pg.click('#edProjZip'); await pg.wait_for_function('window.__zip', timeout=15000)
        r = await T("async()=>{ const z=window.__zip; const Z=await __T.zipRead(await z.blob.arrayBuffer()); return {name:z.name, files:[...Z.keys()].sort()}; }")
        check('«Guardar como paquete»: un .zip con el proyecto, sus imágenes y una vista', r['name'] == 'prueba zip.zip' and r['files'] == ['imagenes/imagen-1.png', 'prueba zip.krafsti', 'vista.png'], r)
        await T("()=>{ delete window.showSaveFilePicker; }")
        await clear()
        await T("async()=>{ const z=window.__zip; const dt=new DataTransfer(); dt.items.add(new File([z.blob],z.name,{type:'application/zip'})); const i=document.getElementById('edProjFile'); i.files=dt.files; i.dispatchEvent(new Event('change')); }")
        await pg.wait_for_timeout(1500)
        r = await T("()=>{ const L=__T.ED.layers; return {n:L.length, tipos:L.map(x=>x.type), nombre:__T.ED.name, img:L.filter(x=>x.type==='img').every(x=>__T.EDSRC.get(x.src)&&__T.EDSRC.get(x.src).width===300)}; }")
        check('«Abrir archivo…» con el .zip trae el proyecto y sus imágenes', r['n'] == 2 and r['nombre'] == 'prueba zip' and r['img'], f"{r} · {await toast()}")
        # (1.48) Nuevo · Abrir · Guardar en la cabecera; «Exportar» en el panel; pestañas en dos filas
        r = await T("()=>({u:document.getElementById('hUndo').textContent.trim(), r:document.getElementById('hRedo').textContent.trim(), ul:document.getElementById('hUndo').getAttribute('aria-label'), tab:document.querySelector('#edPTabs [data-pane=save]').textContent, tabBg:document.querySelector('#pageBg .ptabs [data-pane=save]').textContent})")
        check('(1.48) deshacer y rehacer solo con icono; la pestaña se llama «Exportar»', r == {'u': '', 'r': '', 'ul': 'Deshacer', 'tab': 'Exportar', 'tabBg': 'Exportar'}, r)
        r = await T("()=>{ const b=[...document.querySelectorAll('#edPTabs button')].map(x=>Math.round(x.getBoundingClientRect().top)); return [b[0]===b[2], b[3]>b[0]+10]; }")
        check('(1.48) las pestañas del panel van en dos filas de tres', r == [True, True], r)
        await add('#edAddText'); await pg.wait_for_timeout(700)
        check('(1.48) con cambios sin guardar, Guardar lleva un puntito', await pg.is_visible('#hSaveDot'))
        await pg.click('#hSaveMore'); ok1 = await pg.is_visible('#edProjName') and await pg.is_visible('#edProjZip')
        await pg.keyboard.press('Escape'); ok2 = await pg.is_hidden('#hSavePop')
        await pg.click('#hOpenMore'); ok3 = await pg.is_visible('#edProjOpen') and await pg.is_visible('#edProjOpenDir')
        await pg.mouse.click(700, 600); ok4 = await pg.is_hidden('#hOpenPop')
        check('(1.48) las flechitas abren y cierran sus menús (nombre, carpeta, archivo, paquete; abrir archivo o carpeta)', [ok1, ok2, ok3, ok4] == [True] * 4, [ok1, ok2, ok3, ok4])
        await T("()=>{ window.__saved=null; window.showSaveFilePicker=async o=>({name:o.suggestedName, async createWritable(){ return {write:async d=>{ window.__saved={name:o.suggestedName,d}; }, close:async()=>{}}; }}); }")
        await pg.click('#hSave'); await pg.wait_for_timeout(300)
        dlg = await T("()=>document.getElementById('edSaveDlg').open")
        if dlg: await pg.click('#edDlgFile')
        await pg.wait_for_function('window.__saved', timeout=10000); await pg.wait_for_timeout(600)
        r = await T("()=>({tx:document.getElementById('hSaveTx').textContent, dot:document.getElementById('hSaveDot').hidden, name:window.__saved.name})")
        check('(1.48) Guardar de la cabecera guarda el proyecto, quita el puntito y dice «Guardado ✓»', r['tx'] == 'Guardado ✓' and r['dot'] and r['name'].endswith('.krafsti'), r)
        await T("()=>{ delete window.showSaveFilePicker; }")
        await pg.click('#tabVec'); await pg.wait_for_timeout(300)
        r = await T("()=>({save:document.getElementById('hSave').title, more:document.getElementById('hSaveMore').disabled})")
        await pg.click('#tabEd'); await pg.wait_for_timeout(200)
        check('(1.48) en Vectorizar, Guardar guarda el trabajo de Vectorizar', 'Vectorizar' in r['save'] and r['more'], r)
        # (1.49) pulido
        check('(1.49) la primera vez se abre sola la guía con la bienvenida, y la segunda ya no', guia0 == [True, 'Bienvenido a Krafsti Studio', False], guia0)
        r = await T("()=>({ed:[...document.querySelectorAll('#pageEd [data-pane=save] .label')].map(x=>x.textContent), btn:['edPair','edSvg','edDl','edCmykPdf','dl','bgDl','cAll'].map(i=>document.getElementById(i).textContent.trim())})")
        check('(1.49) Exportar: primero la plancha, láser + eufyMake y SVG, al final imprenta', r['ed'] == ['Plancha: colocar las piezas', 'Láser + eufyMake', 'SVG para la láser', 'Impresora 3D', 'Imagen (PNG, JPG o PSD)', 'Para imprenta (CMYK)'], r['ed'])
        check('(1.49) los botones de sacar archivos dicen «Exportar…»', all(t.startswith('Exportar') for t in r['btn']), r['btn'])
        r = await T("()=>({pen:document.getElementById('edPenBtn').hidden, vw:document.querySelector('.vecwork').hidden, bu:document.getElementById('bgUndo').hidden, pu:document.getElementById('bgPUndo').parentElement.hidden, eg:!!document.getElementById('edEmptyGuide')})")
        check('(1.49) fuera los duplicados (pluma, guardar/abrir de Vectorizar, deshacer de Retocar)', all(r.values()), r)
        await pg.click('#tabConv'); await pg.wait_for_timeout(50); r = [await pg.is_disabled('#hSave'), await pg.is_disabled('#hOpen')]
        await pg.click('#tabVec'); await pg.wait_for_timeout(50); r.append(await pg.is_enabled('#hNew'))
        await pg.click('#tabEd'); await pg.wait_for_timeout(100)
        check('(1.49) Abrir y Guardar se ponen al día al cambiar de pestaña; Nuevo vale en Vectorizar', r == [True, True, True], r)
        # (1.50) ventana estrecha (Windows al 125 % en un portátil de 1366 px): tres columnas y cabecera en una línea
        await pg.set_viewport_size({'width': 1093, 'height': 600}); await pg.wait_for_timeout(400)
        r = await T("""()=>{ const a=document.querySelector('#pageEd aside.panel').getBoundingClientRect(), b=document.querySelector('#pageEd .edbed').getBoundingClientRect(), c=document.querySelector('#pageEd aside.edlayers').getBoundingClientRect(), h=document.querySelector('header').getBoundingClientRect();
          return {fila: Math.abs(a.top-c.top)<30 && a.right<=b.left && b.right<=c.left, lienzo: Math.round(b.width), cab: Math.round(h.height), ancho: document.documentElement.scrollWidth<=innerWidth}; }""")
        await pg.set_viewport_size({'width': 1600, 'height': 950}); await pg.wait_for_timeout(300)
        check('(1.50) a 1093 × 600: panel, lienzo y capas en una fila, cabecera en una línea y nada se sale', r['fila'] and r['lienzo'] > 500 and r['cab'] < 60 and r['ancho'], r)
        # (1.51) pegar imágenes, corte sugerido, sangrado con los colores del dibujo, corte desde el MCP, ↺ y «Enviar comentario»
        await pg.click('#tabEd'); await clear()
        n0 = await T("()=>__T.ED.layers.length")
        await T("""async()=>{ const c=document.createElement('canvas'); c.width=60; c.height=40; const g=c.getContext('2d'); g.fillStyle='#2a7'; g.fillRect(0,0,60,40);
          const b=await new Promise(r=>c.toBlob(r,'image/png')); const dt=new DataTransfer(); dt.items.add(new File([b],'image.png',{type:'image/png'}));
          document.body.dispatchEvent(new ClipboardEvent('paste',{clipboardData:dt,bubbles:true})); }""")
        await pg.wait_for_timeout(800)
        r = await T("()=>({n:__T.ED.layers.length, name:__T.ED.layers.length?__T.edName(__T.ED.layers[__T.ED.layers.length-1]):''})")
        check('(1.51) Ctrl+V (pegar) en el navegador añade la imagen copiada como capa', r['n'] == n0 + 1, r)
        await T("""()=>{ window.__clipOrig=navigator.clipboard.read; navigator.clipboard.read=async()=>{ const c=document.createElement('canvas'); c.width=30; c.height=30; c.getContext('2d').fillRect(0,0,30,30);
          const b=await new Promise(r=>c.toBlob(r,'image/png')); return [{types:['image/png'], getType:async()=>b}]; }; }""")
        await add('#edPaste'); await pg.wait_for_timeout(800)
        r2 = await T("()=>__T.ED.layers.length")
        await T("()=>{ navigator.clipboard.read=async()=>[{types:['text/plain'], getType:async()=>new Blob(['hola'],{type:'text/plain'})}]; }")
        await add('#edPaste'); await pg.wait_for_timeout(500)
        msg = await T("()=>document.getElementById('edToast').textContent")
        check('(1.51) el botón «Pegar imagen» pega lo copiado y, si no hay imagen, lo explica', r2 == n0 + 2 and 'No hay ninguna imagen copiada' in msg, [r2, msg[:60]])
        # corte sugerido
        await clear(); await add('[data-shape=ellipse]'); await pg.wait_for_timeout(300)
        await ev("()=>__T.edPane('save')"); await pg.click('#edPair'); await pg.wait_for_timeout(500)
        r = await T("()=>({open:document.getElementById('edCutDlg').open, n:document.querySelectorAll('#edCutList .cutcand').length})")
        await T("()=>{ window.__saved2=[]; window.showSaveFilePicker=async o=>({name:o.suggestedName, async createWritable(){ return {write:async d=>{ window.__saved2.push(o.suggestedName); }, close:async()=>{}}; }}); }")
        await pg.click('#edCutList .cutcand'); await pg.wait_for_timeout(1500)
        r2 = await T("()=>({cut:__T.ED.layers.some(L=>L.cut), saved:window.__saved2})")
        await T("()=>{ delete window.showSaveFilePicker; }")
        check('(1.51) sin línea de corte, «Exportar para láser + eufyMake» pregunta cuál es y la marca', r['open'] and r['n'] == 1 and r2['cut'], [r, r2])
        # sangrado con los colores del dibujo
        r = await T("""()=>{ const c=document.createElement('canvas'); c.width=40; c.height=40; const g=c.getContext('2d'); g.fillStyle='#ff0000'; g.fillRect(10,10,20,20);
          __T.edBleedGrow(g,40,40,4); const d=g.getImageData(7,20,1,1).data, far=g.getImageData(2,20,1,1).data; return [d[0],d[3],far[3]]; }""")
        check('(1.51) el sangrado estira los colores del dibujo hacia fuera (y solo lo pedido)', r == [255, 255, 0], r)
        # MCP: marcar la línea de corte
        r = await T("""async()=>{ const id=__T.ED.layers[0].id; await window.__krafstiMCP.llamar('cambiar_capa',{id, linea_de_corte:false}); const a=__T.ED.layers[0].cut;
          await window.__krafstiMCP.llamar('cambiar_capa',{id, linea_de_corte:true}); let v=await window.__krafstiMCP.llamar('ver_diseno',{}); if(typeof v==='string') v=JSON.parse(v); if(v && v.content) v=JSON.parse(v.content[0].text);
          return [!!a, v.capas_de_abajo_arriba[0].linea_de_corte===true]; }""")
        check('(1.51) un asistente (MCP) puede marcar y desmarcar la línea de corte', r == [False, True], r)
        # ↺
        await ev("()=>__T.edPane('layer')")
        await T("()=>{ const r=document.getElementById('edFe'); r.value=9; r.dispatchEvent(new Event('input',{bubbles:true})); r.dispatchEvent(new Event('change',{bubbles:true})); window.__krRst(); }")
        vis = await T("()=>!document.getElementById('edFe').__rst.hidden")
        await T("()=>document.getElementById('edFe').__rst.click()"); await pg.wait_for_timeout(300)
        r = await T("()=>({v:document.getElementById('edFe').value, fe:(__T.edSelL().fx||{}).fe||0, h:document.getElementById('edFe').__rst.hidden, n:document.querySelectorAll('.field .rst').length})")
        check('(1.51) ↺ aparece al cambiar una barra y la devuelve a su valor de inicio (también en la capa)', vis and r['v'] == '0' and r['fe'] == 0 and r['h'] and r['n'] > 60, [vis, r])
        # «Enviar comentario»
        await T("()=>{ window.__opened=null; window.open=(u)=>{ window.__opened=u; return {}; }; }")
        await pg.click('#hGuide'); await pg.click('#fbOpen'); await pg.fill('#fbText', 'No pega la imagen'); await pg.click('#fbGitHub'); await pg.wait_for_timeout(300)
        u = await T("()=>window.__opened||''")
        await pg.click('#fbClose')
        check('(1.51) «Enviar comentario» abre GitHub con el texto, la versión y el sistema', u.startswith('https://github.com/krafsti/krafsti-studio/issues/new?title=Fallo%3A%20No%20pega') and 'Versi%C3%B3n' in u, u[:120])
        await T("()=>{ if(window.__clipOrig) navigator.clipboard.read=window.__clipOrig; }")
        # (1.52) Vectorizar → Componer en capas, y pieza para impresora 3D (.stl)
        await clear(); await pg.click('#tabVec'); await pg.wait_for_timeout(2500)
        ncol = await T("()=>{ const T=__T.S.trace; return T.layers.filter((L,i)=>__T.S.include[i]&&L.paths.length).length; }")
        await pg.click('#vecToEd'); await pg.wait_for_timeout(2500)
        r = await T("()=>({page:!document.getElementById('pageEd').hidden, n:__T.ED.layers.length, tipos:[...new Set(__T.ED.layers.map(L=>L.type))], chain:new Set(__T.ED.layers.map(L=>L.fold||'')).size, carpeta:(__T.ED.layers[0].foldName||''), nombre:__T.edName(__T.ED.layers[0])})")
        check('(1.52) «Llevar a Componer» trae una capa de trazo por color, en una carpeta', r['page'] and r['n'] == ncol and r['tipos'] == ['path'] and r['chain'] == 1 and 'colores' in r['carpeta'] and r['nombre'].startswith('Color 1'), [ncol, r])
        await clear(); await add('#edAddText'); await pg.wait_for_timeout(300)
        await add('label[for=ebh-one]'); await pg.click('#edBaseBtn'); await pg.wait_for_timeout(1500)
        await T("""()=>{ window.__files3={}; window.showSaveFilePicker=async o=>({name:o.suggestedName, async createWritable(){ const parts=[]; return {write:async d=>{ parts.push(d); }, close:async()=>{ window.__files3[o.suggestedName]=new Uint8Array(await new Blob(parts).arrayBuffer()); }}; }}); }""")
        await ev("()=>__T.edPane('save')"); await pg.fill('#ed3dT', '3'); await pg.click('#ed3d'); await pg.wait_for_timeout(3000)
        names = await T("()=>Object.keys(window.__files3)")
        stl = bytes(await T("()=>{ const k=Object.keys(window.__files3).find(n=>n.endsWith('.stl')); return k?Array.from(window.__files3[k]):[]; }"))
        await T("()=>{ delete window.showSaveFilePicker; }")
        import struct
        ok = len(stl) > 84
        if ok:
            nt = struct.unpack('<I', stl[80:84])[0]; ok = len(stl) == 84 + 50 * nt
            V = {}; E = {}; zs = set(); xs = []; ys = []
            for i in range(nt):
                base = 84 + 50 * i + 12
                pts = [struct.unpack('<3f', stl[base + 12 * k: base + 12 * k + 12]) for k in range(3)]
                ids = []
                for q in pts:
                    key = tuple(round(c, 4) for c in q); ids.append(V.setdefault(key, len(V))); zs.add(round(q[2], 3)); xs.append(q[0]); ys.append(q[1])
                for a, b2 in ((ids[0], ids[1]), (ids[1], ids[2]), (ids[2], ids[0])):
                    E[(a, b2)] = E.get((a, b2), 0) + 1
            estanca = all(E.get((b2, a), 0) == c for (a, b2), c in E.items())   # cada arista, una vez en cada sentido
            euler = len(V) - len(E) // 2 + nt
            r = {'tri': nt, 'estanca': estanca, 'z': sorted(zs), 'ancho': round(max(xs) - min(xs), 1), 'alto': round(max(ys) - min(ys), 1), 'agujeros': (2 - euler) // 2}
        else: r = {'bytes': len(stl)}
        check('(1.52) la pieza 3D sale como STL cerrado, de 3 mm, con su agujero, y con el PNG para la UV', ok and r['estanca'] and r['z'] == [0.0, 3.0] and r['agujeros'] == 1 and any(n.endswith('_impresion.png') for n in names), [names, r])
        # (1.59) la misma pieza en colores (.3mf): base + el texto encima (en relieve o al ras), cada parte cerrada y con su extrusor
        import zipfile, xml.etree.ElementTree as ET
        def lee3mf(data):
            z = zipfile.ZipFile(io.BytesIO(data)); ns = {'m': 'http://schemas.microsoft.com/3dmanufacturing/core/2015/02'}
            root = ET.fromstring(z.read('3D/3dmodel.model')); out = []
            cols = [b.get('displaycolor') for b in root.findall('.//m:basematerials/m:base', ns)]
            for o in root.findall('.//m:object', ns):
                mesh = o.find('m:mesh', ns)
                if mesh is None: continue
                V = [(float(v.get('x')), float(v.get('y')), float(v.get('z'))) for v in mesh.findall('m:vertices/m:vertex', ns)]
                E = {}
                for t in mesh.findall('m:triangles/m:triangle', ns):
                    ids = [int(t.get(k)) for k in ('v1', 'v2', 'v3')]
                    for a2, b2 in ((ids[0], ids[1]), (ids[1], ids[2]), (ids[2], ids[0])): E[(a2, b2)] = E.get((a2, b2), 0) + 1
                out.append({'col': cols[int(o.get('pindex'))], 'z': sorted({round(v[2], 2) for v in V}), 'estanca': all(E.get((b2, a2), 0) == c for (a2, b2), c in E.items())})
            cfg = z.read('Metadata/model_settings.config').decode()
            return out, cfg, sorted(z.namelist())
        res3 = {}
        for modo in ('relieve', 'ras'):
            await T("""()=>{ window.__files3={}; window.showSaveFilePicker=async o=>({name:o.suggestedName, async createWritable(){ const parts=[]; return {write:async d=>{ parts.push(d); }, close:async()=>{ window.__files3[o.suggestedName]=new Uint8Array(await new Blob(parts).arrayBuffer()); }}; }}); }""")
            await pg.select_option('#ed3mfMode', modo); await pg.fill('#ed3mfH', '0.6'); await pg.click('#ed3mf')
            await pg.wait_for_function("Object.keys(window.__files3).some(n=>n.endsWith('.3mf'))", timeout=60000)
            data = bytes(await T("()=>{ const k=Object.keys(window.__files3).find(n=>n.endsWith('.3mf')); return Array.from(window.__files3[k]); }"))
            res3[modo] = lee3mf(data)
            await T("()=>{ delete window.showSaveFilePicker; }")
        (ob, cfg, nombres), (ob2, _, _) = res3['relieve'], res3['ras']
        check('(1.59) 3MF en colores: base de 3 mm y el texto 0,6 mm encima, cada parte cerrada, con su color y su extrusor',
              len(ob) == 2 and all(o['estanca'] for o in ob) and ob[0]['z'] == [0.0, 3.0] and ob[1]['z'] == [3.0, 3.6] and ob[0]['col'] != ob[1]['col']
              and 'key="extruder" value="2"' in cfg and '3D/3dmodel.model' in nombres and '[Content_Types].xml' in nombres, [ob, nombres])
        check('(1.59) 3MF al ras: la pieza queda plana (3 mm) y el color ocupa los últimos 0,6 mm',
              len(ob2) == 3 and all(o['estanca'] for o in ob2) and ob2[0]['z'] == [0.0, 2.4] and ob2[1]['z'] == [2.4, 3.0] and ob2[0]['col'] == ob2[1]['col'] and ob2[2]['z'] == [2.4, 3.0], ob2)
        # (1.61) MCP: plantillas, editar, base para cortar, plancha y salidas para las máquinas (disco simulado)
        MM = lambda n, a={}: ev("async([n,a])=>{ const r=await window.__krafstiMCP.llamar(n,a); return {e:!!r.isError, t:(r.content||[]).map(c=>c.type==='text'?c.text:c.type).join('|')}; }", [n, a])
        await ev("""()=>{ window.__files={}; window.__krafstiApp0=window.__krafstiApp; window.__krafstiApp={writePath:async(p,d)=>{ window.__files[p]= typeof d==='string' ? d.length : d instanceof Blob ? d.size : (d.byteLength||d.length); },
          join:(a,b)=>a+'/'+b, base:p=>p.split('/').pop(), inv:async()=>({}), remember:()=>{}}; }""")
        await MM('nuevo_diseno', {'ancho_mm': 150, 'alto_mm': 150, 'descartar_cambios': True})
        l1 = await MM('lista_de_plantillas'); l2 = await MM('lista_de_plantillas', {'plantilla': 'llavero'})
        c1 = await MM('crear_plantilla', {'plantilla': 'llavero', 'tema': 'navidad', 'valores': {'txt': 'Lucía'}})
        c2 = await MM('crear_plantilla', {'plantilla': 'llavero', 'valores': {'icon': 'dragon'}})
        v = await ev("async()=>{ const r=await window.__krafstiMCP.llamar('ver_diseno',{}); return JSON.parse(r.content[0].text).capas_de_abajo_arriba.map(c=>[c.id,c.plantilla||'',!!c.linea_de_corte,c.texto||'']); }")
        e1 = await MM('editar_plantilla', {'id': v[-1][0], 'valores': {'txt': 'Mateo'}})
        v2 = await ev("()=>__T.ED.layers.filter(L=>L.type==='text').map(L=>L.t.text)")
        x1 = await MM('exportar', {'formato': 'laser_eufymake', 'ruta': '/tmp/k/llavero'})
        x2 = await MM('exportar', {'formato': 'stl', 'ruta': '/tmp/k/llavero', 'grosor_mm': 4})
        x3 = await MM('exportar', {'formato': '3mf', 'ruta': '/tmp/k/llavero', 'colores': 'al_ras'})
        f1 = await ev("()=>Object.keys(window.__files).sort()")
        check('(1.61) MCP: lista las plantillas y sus campos, crea un llavero con tema, avisa de un dibujo que no existe y lo edita en su sitio',
              not l1['e'] and '"topper"' in l1['t'] and '"txt"' in l2['t'] and 'corazon' in l2['t'] and not c1['e'] and 'Llavero' in c1['t'] and c2['e'] and 'dragon' in c2['t']
              and [x[1] for x in v] == ['llavero'] * 3 and v[0][2] and not e1['e'] and v2 == ['Mateo'], [l1['t'][:200], c1, c2, v, e1, v2])
        check('(1.61) MCP: exporta láser + eufyMake (SVG + PNG), STL (+ PNG) y 3MF con un nombre de base',
              not (x1['e'] or x2['e'] or x3['e']) and f1 == ['/tmp/k/llavero_colores.3mf', '/tmp/k/llavero_corte.svg', '/tmp/k/llavero_impresion.png', '/tmp/k/llavero_pieza3d.stl'], [x1, x2, x3, f1])
        await MM('nuevo_diseno', {'ancho_mm': 60, 'alto_mm': 40, 'descartar_cambios': True})
        await MM('anadir_texto', {'texto': 'HOLA', 'alto_mm': 12})
        b1 = await MM('pieza_para_cortar', {'margen_mm': 3, 'agujeros': 'dos', 'color': '#f4e1c1'})
        rb = await ev("()=>{ const B=__T.ED.layers.find(L=>L.base); return B ? [__T.ED.layers.indexOf(B), B.cut, B.p.fill.c1, B.base.hole] : null; }")
        await MM('duplicar_capa', {'id': (await ev("()=>__T.ED.layers.find(L=>L.base).id"))})
        p1 = await MM('colocar_en_plancha', {'ancho_mm': 200, 'alto_mm': 150})
        j1 = await MM('exportar', {'formato': 'plantilla_colocacion', 'ruta': '/tmp/k/plancha'})
        f2 = await ev("()=>Object.keys(window.__files).filter(k=>k.includes('plancha'))")
        check('(1.61) MCP: base para cortar alrededor de un texto (debajo, ✂, con su color y dos agujeros), colocar en la plancha y su plantilla de colocación',
              not b1['e'] and rb == [0, True, '#f4e1c1', 'two'] and not p1['e'] and 'plancha de 200 × 150 mm' in p1['t'] and not j1['e'] and f2 == ['/tmp/k/plancha_plantilla_colocacion.svg'], [b1, rb, p1, j1, f2])
        await ev("()=>{ window.__krafstiApp=window.__krafstiApp0; delete window.__krafstiApp0; }")
        # (1.62) MCP: la Guía para el asistente y dónde está el usuario (sin cambiarle de pestaña)
        g0 = await MM('guia')
        g1 = await MM('guia', {'buscar': 'quiero hacer un llavero'})
        g2 = await MM('guia', {'buscar': 'pasar una foto a dibujo para grabar'})
        g3 = await MM('guia', {'buscar': 'un topper para la tarta de mi nieta'})
        await pg.click('#tabBg')
        vd = await ev("async()=>{ const r=await window.__krafstiMCP.llamar('ver_diseno',{}); return [JSON.parse(r.content[0].text).pantalla.pestana_abierta, !document.getElementById('pageBg').hidden]; }")
        gm = await MM('guia', {'receta': 'Elegir un objeto tocándolo', 'mostrar': True, 'paso': 2})
        gs = await ev("()=>[!document.getElementById('guideCard').hidden, document.getElementById('guideTitle').textContent, document.getElementById('guideStep').textContent, !document.getElementById('guideRing').hidden]")
        await ev("()=>document.getElementById('guideEnd').click()")
        nrec = await ev("()=>window.__krGuia.length")
        check('(1.62) MCP «guia»: lista las recetas, encuentra la que sirve por palabras de la gente y la abre en pantalla en un paso; ver_diseno dice la pestaña sin cambiarla',
              not g0['e'] and g0['t'].count('\n') >= nrec and 'Receta 3' not in g0['t'][:20]
              and '«Llavero, imán' in g1['t'].split('\n')[0] and '«Foto a dibujo de líneas»' in g2['t'].split('\n')[0] and '«Cake topper' in g3['t'].split('\n')[0]
              and vd == ['Retocar', True] and not gm['e'] and gs == [True, 'Elegir un objeto tocándolo', 'Paso 2 de 6', True], [g1['t'][:120], g2['t'][:80], g3['t'][:80], vd, gs])
        g4 = await MM('guia', {'buscar': 'cómo agrupo varias capas'})
        g5 = await MM('guia', {'buscar': 'un imán con tema de navidad'})
        g6 = await MM('guia', {'buscar': 'ponerle sombra a un texto'})
        g7 = await MM('guia', {'buscar': 'recortar los bordes de una foto'})
        mm = await ev("()=>{ const a=new Float64Array(300000); for(let i=0;i<a.length;i++) a[i]=Math.sin(i)*1000; try{ return __T.edMinMax(Array.from(a)).map(v=>Math.round(v)); }catch(e){ return String(e); } }")
        nm = await ev("()=>{ document.getElementById('ed3mfInfo').innerHTML=''; return 1; }")
        check('(1.64) Guía: recetas de sombras y de recortar los bordes; mínimo y máximo de listas enormes sin romper',
              '«Sombras para dar volumen»' in g6['t'].split('\n')[0] and '«Recortar los bordes de una imagen»' in g7['t'].split('\n')[0] and mm == [-1000, 1000], [g6['t'][:80], g7['t'][:80], mm])
        # (1.64) MCP: Vectorizar
        await ev("""()=>{ window.__files={}; window.__krafstiApp0=window.__krafstiApp; window.__krafstiApp={writePath:async(p,d)=>{ window.__files[p]= typeof d==='string' ? d.length : d instanceof Blob ? d.size : (d.byteLength||d.length); },
          join:(a,b)=>a+'/'+b, base:p=>p.split('/').pop(), inv:async()=>({}), remember:()=>{}}; }""")
        vb64 = await ev("()=>{ const c=document.createElement('canvas'); c.width=300; c.height=200; const g=c.getContext('2d'); g.fillStyle='#fff'; g.fillRect(0,0,300,200); g.fillStyle='#d03030'; g.beginPath(); g.arc(90,100,60,0,7); g.fill(); g.fillStyle='#2050c0'; g.fillRect(170,50,100,100); return c.toDataURL('image/png').split(',')[1]; }")
        await ev("()=>{ const m=document.getElementById('m-fill'); window.__modo0=document.querySelector('input[name=mode]:checked').id; }")
        J = lambda t: __import__('json').loads(t[t.index('{'):t.index(' — Para')]) if '{' in t and ' — Para' in t else {}
        v1 = await MM('vectorizar', {'base64': vb64, 'nombre': 'logo', 'modo': 'ilustracion', 'ancho_mm': 90})
        r1 = J(v1['t']); vis = await ev("()=>!document.getElementById('pageVec').hidden")
        v2 = await MM('vectorizar', {'ajustes': {'noexiste': 3}})
        ids = [f['id'] for f in r1.get('ajustes', [])]
        fondo = [c['n'] for c in r1.get('colores', []) if c.get('fondo')]
        v3 = await MM('vectorizar', {'quitar_colores': [str(n) for n in fondo]})
        r3 = J(v3['t'])
        e1 = await MM('exportar_vectorizado', {'ruta': '/tmp/k/logo'})
        n0 = await ev("()=>__T.ED.layers.length")
        c1 = await MM('vectorizar_a_componer')
        n1 = await ev("()=>[__T.ED.layers.length, !document.getElementById('pageEd').hidden]")
        v4 = await MM('vectorizar', {'modo': 'relieve'})
        e2 = await MM('exportar_vectorizado', {'ruta': '/tmp/k/logo'})
        fl = await ev("()=>Object.keys(window.__files).sort()")
        await ev("()=>{ const r=document.getElementById(window.__modo0); r.checked=true; r.dispatchEvent(new Event('change')); window.__krafstiApp=window.__krafstiApp0; delete window.__krafstiApp0; }")
        check('(1.64) MCP Vectorizar: trae la imagen, cambia modo y ajustes, quita el fondo, guarda SVG y relieve y lo lleva a Componer en capas',
              not v1['e'] and v1['t'].startswith('image|') and vis and r1.get('modo') == 'ilustracion' and abs(r1['tamano_mm']['ancho'] - 90) < 0.5 and 'iColors' in ids
              and v2['e'] and len(fondo) == 1 and not [c for c in r3['colores'] if c.get('fondo') and c['incluido']]
              and not e1['e'] and '/tmp/k/logo_laser.svg' in fl and not c1['e'] and n1[0] > n0 and n1[1]
              and not v4['e'] and 'relieve' in v4['t'] and fl == ['/tmp/k/logo_color.png', '/tmp/k/logo_laser.svg', '/tmp/k/logo_relieve.png'],
              [v1['t'][:160], ids, v2['t'][:90], fondo, e1['t'][:80], c1['t'][:100], n0, n1, v4['t'][:60], e2['t'][:60], fl])
        # (1.65) capas 3D: grosor y altura por capa, vista 3D para tocar piezas, STL y 3MF con piezas separadas
        await ev("""()=>{ window.__files={}; window.__krafstiApp0=window.__krafstiApp; window.__krafstiApp={writePath:async(p,d)=>{ window.__files[p]= typeof d==='string' ? d.length : d instanceof Blob ? d.size : (d.byteLength||d.length); },
          join:(a,b)=>a+'/'+b, base:p=>p.split('/').pop(), inv:async()=>({}), remember:()=>{}}; }""")
        await MM('nuevo_diseno', {'ancho_mm': 160, 'alto_mm': 100, 'descartar_cambios': True})
        await MM('anadir_forma', {'tipo': 'rectangulo', 'ancho_mm': 120, 'alto_mm': 40, 'x_mm': 80, 'y_mm': 50, 'color': '#d94f30'})
        await MM('anadir_texto', {'texto': 'TU TEXTO', 'x_mm': 80, 'y_mm': 50, 'ancho_mm': 90, 'color': '#1c1a17', 'fuente': 'Bebas Neue'})
        d3ids = await ev("()=>__T.ED.layers.filter(L=>!L.tz).map(L=>L.id)")
        await ev("([a])=>{ __T.edSelect(__T.edById(a)); __T.edSyncProps(); }", [d3ids[1]])
        ui0 = await ev("()=>[!document.getElementById('edD3Wrap').hidden, document.getElementById('edD3On').checked]")
        await MM('cambiar_capa', {'id': d3ids[0], 'pieza_3d': True, 'grosor_mm': 3})
        await MM('cambiar_capa', {'id': d3ids[1], 'grosor_mm': 2})
        pz = await ev("async()=>(await __T.d3Pieces()).map(p=>[p.name, p.t, p.z0])")
        v3 = await MM('vista_3d')
        s1 = await MM('exportar', {'formato': 'stl', 'ruta': '/tmp/k/letrero'})
        s2 = await MM('exportar', {'formato': '3mf', 'ruta': '/tmp/k/letrero'})
        s3 = await MM('exportar', {'formato': '3mf', 'ruta': '/tmp/k/letrero', 'piezas': 'separadas'})
        mod = await ev("""async()=>{ const r=await __T.d3Parts(true), m=__T.tmfModel(r.parts,'x',{sep:true}).model; return [(m.match(/<item /g)||[]).length, m.includes('<components>')]; }""")
        await MM('cambiar_capa', {'id': d3ids[1], 'altura_mm': 1})
        pz2 = await ev("async()=>(await __T.d3Pieces()).map(p=>[p.t, p.z0])")
        # en la vista: tocar el texto y subirle el grosor con «+»
        await ev("()=>document.getElementById('edPv3d').click()"); await pg.wait_for_timeout(2500)
        bb = await ev("()=>{ const r=document.getElementById('pvCanvas').getBoundingClientRect(); return [r.left,r.top,r.width,r.height]; }")
        hit = await ev("""([l,t,w,h])=>{ for(let y=0.3;y<0.8;y+=0.02) for(let x=0.3;x<0.7;x+=0.02){ const p=window.__krD3.pvPick(l+w*x,t+h*y); if(p && p.L.type==='text') return [x,y]; } return null; }""", bb)
        ui1 = None
        if hit:
            await pg.mouse.click(bb[0] + bb[2] * hit[0], bb[1] + bb[3] * hit[1]); await pg.wait_for_timeout(300)
            await pg.click('[data-d3="t:0.5"]'); await pg.wait_for_timeout(2500)
            ui1 = await ev("()=>[document.getElementById('pvEdName').textContent, +document.getElementById('pvEdT').value, __T.edById(%d).d3.t]" % d3ids[1])
        await ev("()=>document.getElementById('pvClose').click()")
        fl = await ev("()=>Object.keys(window.__files).sort()")
        await ev("()=>{ window.__krafstiApp=window.__krafstiApp0; delete window.__krafstiApp0; }")
        check('(1.65) capas 3D: grosor y altura por capa (también textos), apiladas solas; vista 3D tocando la pieza; STL montado y por piezas; 3MF montado o por separado',
              ui0 == [True, False] and pz == [['Rectángulo', 3, 0], ['«TU TEXTO»', 2, 3]] and v3['t'].startswith('image|') and 'piezas 3D' in v3['t']
              and not s1['e'] and not s2['e'] and not s3['e'] and mod == [2, False] and pz2 == [[3, 0], [2, 1]] and ui1 == ['«TU TEXTO»', 2.5, 2.5]
              and fl == ['/tmp/k/letrero_1_Rectangulo.stl', '/tmp/k/letrero_2_TU_TEXTO.stl', '/tmp/k/letrero_montado.3mf', '/tmp/k/letrero_pieza3d.stl', '/tmp/k/letrero_piezas.3mf'],
              [ui0, pz, v3['t'][:60], s1['t'][:80], mod, pz2, hit, ui1, fl])
        # (1.67) piezas por separado boca abajo (giro, no espejo) y laminadores
        await ev("""()=>{ window.__files={}; window.__krafstiApp0=window.__krafstiApp; window.__krafstiApp={writePath:async(p,d)=>{ window.__files[p]=1; },
          join:(a,b)=>a+'/'+b, base:p=>p.split('/').pop(), inv:async()=>({}), remember:()=>{}}; }""")
        await MM('nuevo_diseno', {'ancho_mm': 160, 'alto_mm': 100, 'descartar_cambios': True})
        await MM('anadir_forma', {'tipo': 'rectangulo', 'ancho_mm': 120, 'alto_mm': 40, 'x_mm': 80, 'y_mm': 50, 'color': '#d94f30'})
        await MM('anadir_texto', {'texto': 'TU TEXTO', 'x_mm': 80, 'y_mm': 40, 'ancho_mm': 90, 'color': '#1c1a17', 'fuente': 'Bebas Neue'})
        fids = await ev("()=>__T.ED.layers.filter(L=>!L.tz).map(L=>L.id)")
        await MM('cambiar_capa', {'id': fids[0], 'pieza_3d': True, 'grosor_mm': 3})
        await MM('cambiar_capa', {'id': fids[1], 'pieza_3d': True, 'grosor_mm': 2})
        fui = await ev("()=>{ __T.d3SyncExport(); const c=document.getElementById('ed3dFlip'); return [!document.getElementById('ed3dFlipWrap').hidden, c.checked]; }")
        fv = await ev("""async()=>{
          const vol=tr=>{ let v=0; tr.forEach(([a,b,c])=>{ v+=(a[0]*(b[1]*c[2]-b[2]*c[1])-a[1]*(b[0]*c[2]-b[2]*c[0])+a[2]*(b[0]*c[1]-b[1]*c[0]))/6; }); return v; };
          const zr=tr=>{ let z0=Infinity,z1=-Infinity; tr.forEach(t=>t.forEach(v=>{ if(v[2]<z0)z0=v[2]; if(v[2]>z1)z1=v[2]; })); return [+z0.toFixed(3),+z1.toFixed(3)]; };
          const up=await __T.d3Parts(true,false), dn=await __T.d3Parts(true,true), mo=await __T.d3Parts(false,true);
          // la cara de arriba del texto (z=t) tiene que acabar en z=0: misma área de triángulos planos en z=t (arriba) y en z=0 (abajo)
          const flat=(tr,z)=>tr.filter(t=>t.every(v=>Math.abs(v[2]-z)<1e-6)).reduce((a,[p,q,r])=>a+Math.abs((q[0]-p[0])*(r[1]-p[1])-(r[0]-p[0])*(q[1]-p[1]))/2,0);
          const T=up.parts[1], D=dn.parts[1];
          return [up.parts.map(p=>vol(p.tris)>0), dn.parts.map(p=>vol(p.tris)>0), dn.parts.map(p=>zr(p.tris)),
            Math.abs(vol(T.tris)-vol(D.tris))<1e-3*Math.abs(vol(T.tris)), Math.abs(flat(T.tris,2)-flat(D.tris,0))<1e-3*flat(T.tris,2),
            mo.parts.map(p=>zr(p.tris)) ]; }""")
        f3 = await MM('exportar', {'formato': '3mf', 'ruta': '/tmp/k/flip', 'piezas': 'separadas'})
        f4 = await MM('exportar', {'formato': '3mf', 'ruta': '/tmp/k/flip', 'piezas': 'separadas', 'boca_abajo': False})
        await ev("()=>{ window.__krafstiApp=window.__krafstiApp0; delete window.__krafstiApp0; }")
        cura = await ev("()=>{ const h=document.documentElement.innerHTML; return [/\\bCura\\b/.test(h), h.includes('OrcaSlicer o PrusaSlicer')]; }")
        gf = await MM('guia', {'buscar': 'las letras salen al revés en orca, quiero la cara lisa contra la cama'})
        check('(1.67) piezas 3D por separado boca abajo (giro, no espejo; la cara de arriba contra la cama), montadas sin cambios, MCP boca_abajo; laminadores sin Cura',
              fui == [True, True] and fv[0] == [True, True] and fv[1] == [True, True] and fv[2] == [[0, 3], [0, 2]] and fv[3] and fv[4]
              and fv[5] == [[0, 3], [3, 5]] and not f3['e'] and 'boca abajo' in f3['t'] and not f4['e'] and 'boca arriba' in f4['t']
              and cura == [False, True] and '3D' in gf['t'].split('\n')[0],
              [fui, fv, f3['t'][:90], f4['t'][:90], cura, gf['t'][:80]])
        # (1.69) cotas: ver y escribir medidas (rectángulo, lado de un trazo), papel de cada capa, MCP y Guía
        await MM('nuevo_diseno', {'ancho_mm': 150, 'alto_mm': 150, 'descartar_cambios': True})
        await MM('anadir_forma', {'tipo': 'rectangulo', 'ancho_mm': 60, 'alto_mm': 30, 'x_mm': 75, 'y_mm': 75, 'color': '#d94f30'})
        await pg.click('#tabEd'); rid = await ev("()=>__T.ED.layers[0].id")
        await ev("(i)=>{ __T.ED.sel=i; __T.edSelChanged(); }", rid)
        wmm = "(i)=>{ const L=__T.edById(i); return Math.round(__T.pxMm(L.sh.w*L.s)*10)/10; }"
        k0 = await ev(wmm, rid)
        await pg.click('#edCotasBtn'); await pg.wait_for_timeout(150)
        k1 = await ev("()=>[document.getElementById('edCotasBtn').getAttribute('aria-pressed'), window.__krCotas.etiquetas().map(l=>l.f)]")
        xy = await ev("()=>{ const l=window.__krCotas.etiquetas().find(x=>x.f==='w'), r=document.getElementById('edBed').getBoundingClientRect(); return [r.left+l.r.x+l.r.w/2, r.top+l.r.y+l.r.h/2]; }")
        await pg.mouse.click(xy[0], xy[1]); await pg.fill('#edCotaIn', '45'); await pg.press('#edCotaIn', 'Enter'); await pg.wait_for_timeout(150)
        k2 = await ev("(i)=>[__T.ED.sel===i, !document.getElementById('edCotaIn')]", rid); k2.append(await ev(wmm, rid))
        await ev("()=>__T.edUndo()"); k3 = await ev(wmm, rid)
        m1 = await MM('cambiar_capa', {'id': rid, 'radio_esquina_mm': 5})
        pid = await ev("""()=>{ const P=__T.edPt; __T.edAddShape('rect'); const L=__T.edSelL(); L.type='path'; delete L.sh;
            L.p={pts:[P(-100,50),P(-60,-30),P(0,-60),P(60,-30),P(80,50)],closed:true,fill:{t:'solid',c1:'#2b6cb0',c2:'#000',c3:'#000',three:false,ang:0},sw:0,sc:'#000'};
            __T.edSyncProps(); __T.renderEdLayers(); __T.edDraw(); return L.id; }""")
        await pg.wait_for_timeout(150)   # las cotas se calculan al pintar (requestAnimationFrame)
        k4 = await ev("()=>window.__krCotas.etiquetas().filter(l=>l.k==='lado').length")
        m2 = await MM('cambiar_capa', {'id': pid, 'lado': 5, 'largo_mm': 20})
        k5 = await ev("(i)=>{ const L=__T.edById(i); return Math.round(__T.pxMm(__T.cotaLados(L.p.pts,true,L.s)[4].largo)*10)/10; }", pid)
        v1 = await MM('ver_diseno', {})
        await pg.click('#edPTabs [data-pane=layer]'); await pg.select_option('#edPapel', 'pegatina'); await pg.wait_for_timeout(100)
        k6 = await ev("(i)=>[__T.edById(i).papel, window.__krCotas.etiquetas().length, document.querySelector('#edLayerList .edl2.sel .kind').textContent.includes('Pegatina')]", pid)
        gq = await MM('guia', {'buscar': 'poner medidas exactas como en fusion'})
        await pg.click('#edCotasBtn')
        check('(1.69) cotas: medidas de la forma y de cada lado de un trazo, un clic para escribir la medida (deshacer), papel pieza/pegatina, MCP (lado, radio, ver_diseno) y receta',
              k1[0] == 'true' and k1[1] == ['w', 'h'] and k2 == [True, True, 45.0] and k3 == k0 and not m1['e'] and k4 == 5 and not m2['e'] and k5 == 20.0
              and 'radio_esquina_mm' in v1['t'] and 'pegatina' not in v1['t'].split('radio_esquina_mm')[0][-400:] and k6 == ['pegatina', 0, True]
              and 'Medidas exactas con cotas' in gq['t'].split('\n')[0],
              [k0, k1, k2, k3, m1['t'][:80], k4, m2['t'][:80], k5, v1['t'][:200], k6, gq['t'][:60]])
        # (1.69) agujeros: posición (distancia a la pared, Centrar), MCP agujero; varios puntos (Ctrl+A, Ctrl+clic, flechas)
        await MM('nuevo_diseno', {'ancho_mm': 150, 'alto_mm': 150, 'descartar_cambios': True})
        await pg.click('#tabEd')
        await ev("""()=>{ __T.edAddShape('rect'); const L=__T.edSelL(); L.sh.w=__T.mmPx(100)/L.s; L.sh.h=__T.mmPx(70)/L.s; L.x=900; L.y=900; }""")
        ra = await ev("()=>__T.ED.sel")
        await ev("""()=>{ __T.edAddShape('ellipse'); const L=__T.edSelL(); L.sh.w=L.sh.h=__T.mmPx(15)/L.s; L.x=1050; L.y=850; }""")
        await ev("(i)=>__T.edToggleMulti(__T.edById(i))", ra); await ev("()=>__T.edBoolDo('minus')"); await pg.wait_for_timeout(900)
        if not await ev("()=>window.__krCotas.on()"): await pg.click('#edCotasBtn')
        await pg.wait_for_timeout(150)
        h1 = await ev("()=>window.__krCotas.etiquetas().filter(l=>l.k!=='lado').map(l=>l.k+(l.ax||''))")
        ix = await ev("()=>window.__krCotas.etiquetas().findIndex(l=>l.k==='pos'&&l.ax==='y')")
        await ev("(i)=>window.__krCotas.abrir(i)", ix); await pg.click('#edCotaCentro'); await pg.wait_for_timeout(150)
        v2 = json.loads((await MM('ver_diseno', {}))['t'])
        ag = [c for c in v2['capas_de_abajo_arriba'] if c.get('cotas', {}).get('agujeros')][0]['cotas']['agujeros'][0]
        m3 = await MM('cambiar_capa', {'id': await ev("()=>__T.ED.sel"), 'agujero': 1, 'a_la_izquierda_mm': 12})
        v3 = json.loads((await MM('ver_diseno', {}))['t'])
        ag3 = [c for c in v3['capas_de_abajo_arriba'] if c.get('cotas', {}).get('agujeros')][0]['cotas']['agujeros'][0]
        # (1.69) «centrar»: con agujero, solo el agujero; sin él, la capa entera en el lienzo (como en la 1.68)
        cz_caja = "()=>{ const b=__T.edInkBox(__T.edSelL()); return [b.x0,b.y0,b.x1,b.y1].map(v=>Math.round(v)); }"
        cz_id = await ev("()=>__T.ED.sel"); await MM('cambiar_capa', {'id': cz_id, 'x_mm': 70, 'y_mm': 60}); cz_0 = await ev(cz_caja)
        cz_m = await MM('cambiar_capa', {'id': cz_id, 'agujero': 1, 'centrar': 'horizontal'}); cz_1 = await ev(cz_caja)
        cz_v = json.loads((await MM('ver_diseno', {}))['t'])
        cz_a = [c for c in cz_v['capas_de_abajo_arriba'] if c.get('cotas', {}).get('agujeros')][0]['cotas']['agujeros'][0]
        cz_n = await MM('cambiar_capa', {'id': cz_id, 'centrar': 'ambos'}); cz_2 = await ev(cz_caja)
        cz_w = await ev("()=>[__T.ED.W,__T.ED.H]")
        check('(1.69) MCP: centrar un agujero no mueve la pieza, y «centrar» sin agujero sigue centrando la capa en el lienzo',
              not cz_m['e'] and cz_0 == cz_1 and abs(cz_a['a_la_izquierda_mm'] - cz_a['a_la_derecha_mm']) < 0.1 and not cz_n['e']
              and abs(cz_2[0] + cz_2[2] - cz_w[0]) <= 2 and abs(cz_2[1] + cz_2[3] - cz_w[1]) <= 2, [cz_m, cz_0, cz_1, cz_a, cz_n, cz_2, cz_w])
        await MM('deshacer', {'veces': 3})
        await ev("()=>__T.edEditPoints(__T.edSelL())"); await pg.wait_for_timeout(100)
        await pg.keyboard.press('Control+a'); p1 = await ev("()=>window.__krCotas.puntos().length")
        n0 = await ev("()=>__T.edSelL().p.pts.length")
        await pg.keyboard.press('Escape'); p2 = await ev("()=>window.__krCotas.puntos().length")
        pp = await ev("""()=>{ const L=__T.edSelL(), r=document.getElementById('edBed').getBoundingClientRect();
            return L.p.pts.map((q,i)=>{ const s=__T.edScr(__T.edL2D(L,q.x,q.y)); return [q.x, r.left+s.x, r.top+s.y]; }); }""")
        pp = sorted(pp, key=lambda q: -q[0])[:2]
        for q in pp:
            await pg.keyboard.down('Control'); await pg.mouse.click(q[1], q[2]); await pg.keyboard.up('Control')
        p3 = await ev("()=>window.__krCotas.puntos().length")
        w0 = await ev("()=>Math.round(__T.pxMm(__T.edInkBox(__T.edSelL()).x1-__T.edInkBox(__T.edSelL()).x0))")
        for _ in range(6): await pg.keyboard.press('Shift+ArrowRight')
        w1 = await ev("()=>Math.round(__T.pxMm(__T.edInkBox(__T.edSelL()).x1-__T.edInkBox(__T.edSelL()).x0))")
        await pg.keyboard.press('Control+a'); await pg.keyboard.press('Control+g'); await pg.keyboard.press('Escape')
        g1 = await ev("()=>{ const P=__T.edSelL().p.pts; return [P.filter(q=>q.g).length, P.length]; }")
        gp = await ev("""()=>{ const L=__T.edSelL(), r=document.getElementById('edBed').getBoundingClientRect(), q=L.p.pts[1], s=__T.edScr(__T.edL2D(L,q.x,q.y)); return [r.left+s.x, r.top+s.y]; }""")
        await pg.mouse.click(gp[0], gp[1]); g2 = await ev("()=>window.__krCotas.puntos().length")
        await pg.keyboard.press('Control+Shift+g'); g3 = await ev("()=>__T.edSelL().p.pts.filter(q=>q.g).length")
        # Restar con un grupo: el grupo pasa a la forma nueva; distancias exactas en un rectángulo (sin «≈»)
        await pg.keyboard.press('Control+a'); await pg.keyboard.press('Control+g'); await pg.keyboard.press('Escape')
        await ev("()=>__T.edSetTool('move')")
        rb = await ev("()=>__T.ED.sel")
        await ev("""()=>{ __T.edAddShape('ellipse'); const L=__T.edSelL(); L.sh.w=L.sh.h=__T.mmPx(10)/L.s; L.x=780; L.y=960; }""")
        await ev("(i)=>__T.edToggleMulti(__T.edById(i))", rb); await ev("()=>__T.edBoolDo('minus')"); await pg.wait_for_timeout(900)
        await pg.wait_for_timeout(150)
        gb = await ev("()=>{ const L=__T.edSelL(); return [L.p.pts.filter(q=>q.g).length, (L.p.more||[]).length]; }")
        ap = await ev("()=>window.__krCotas.etiquetas().filter(l=>l.k==='pos').map(l=>l.txt.startsWith('≈'))")
        ry = await ev("()=>[window.__krCotas.rayo([{x:0,y:0},{x:10,y:0},{x:0,y:10}],1,1,'x',1), window.__krCotas.rayo([{x:0,y:0},{x:10,y:0},{x:0,y:10}],1,1,'x',-1)]")
        check('(1.69) Restar no pierde los grupos de puntos; «≈» solo si la pared no es recta', gb == [4, 2] and ap and not any(ap) and ry == [8, 1], [gb, ap, ry])
        # un grupo se acota como una caja: solo ancho y alto (sin sus lados de dentro); escribir el ancho lo estira desde el centro
        gk = await ev("()=>window.__krCotas.etiquetas().filter(l=>l.ring===-1).map(l=>l.k+(l.ax||'')).sort()")
        g0 = await ev("()=>{ const L=__T.edSelL(), G=window.__krCotas.grupos(L.p.pts)[0]; return Math.round(__T.pxMm((G.x1-G.x0)*L.s)*10)/10; }")
        iw = await ev("()=>window.__krCotas.etiquetas().findIndex(l=>l.k==='grupo'&&l.ax==='w')")
        await ev("(i)=>window.__krCotas.abrir(i)", iw); await pg.fill('#edCotaIn', '80'); await pg.press('#edCotaIn', 'Enter'); await pg.wait_for_timeout(150)
        gw = await ev("()=>{ const L=__T.edSelL(), G=window.__krCotas.grupos(L.p.pts)[0]; return [Math.round(__T.pxMm((G.x1-G.x0)*L.s)*10)/10, Math.round(__T.pxMm((G.y1-G.y0)*L.s)*10)/10]; }")
        await pg.keyboard.press('Control+z'); await pg.wait_for_timeout(100)
        gz = await ev("()=>{ const L=__T.edSelL(), G=window.__krCotas.grupos(L.p.pts)[0]; return Math.round(__T.pxMm((G.x1-G.x0)*L.s)*10)/10; }")
        # redondear una esquina (como el redondeo de croquis de SolidWorks): «⌒ Redondear», luego «R …» editable; 0 la deja viva
        await ev("()=>__T.edSetTool('move')")
        await ev("""()=>{ const P=__T.edPt; __T.edAddShape('rect'); const L=__T.edSelL(); L.type='path'; delete L.sh; L.x=1500; L.y=1500;
            L.p={pts:[P(-200,-120),P(200,-120),P(200,120),P(-200,120)],closed:true,fill:{t:'solid',c1:'#2b6cb0',c2:'#000',c3:'#000',three:false,ang:0},sw:0,sc:'#000'};
            __T.edSyncProps(); __T.renderEdLayers(); __T.edEditPoints(L); __T.ED.pIdx=1; __T.edDraw(); }""")
        await pg.wait_for_timeout(150)
        ir = await ev("()=>window.__krCotas.etiquetas().findIndex(l=>l.k==='redondear')")
        await ev("(i)=>window.__krCotas.abrir(i)", ir); await pg.fill('#edCotaIn', '5'); await pg.press('#edCotaIn', 'Enter'); await pg.wait_for_timeout(150)
        f1 = await ev("()=>{ const L=__T.edSelL(); return [L.p.pts.length, L.p.pts.filter(q=>q.fr).length]; }")
        rl = await ev("()=>window.__krCotas.etiquetas().filter(l=>l.k==='radio').map(l=>l.txt)")
        ia = await ev("()=>window.__krCotas.etiquetas().findIndex(l=>l.k==='radio')")
        await ev("(i)=>window.__krCotas.abrir(i)", ia); await pg.fill('#edCotaIn', '0'); await pg.press('#edCotaIn', 'Enter'); await pg.wait_for_timeout(150)
        f2 = await ev("()=>__T.edSelL().p.pts.length")
        await ev("()=>__T.edSetTool('move')")
        check('(1.69) redondear una esquina: «⌒ Redondear», cota «R» editable y 0 la deja viva', ir >= 0 and f1 == [5, 2] and len(rl) == 1 and rl[0].startswith('R 5') and f2 == 4, [ir, f1, rl, f2])
        # ventanita «Puntos»: botones para lo mismo que los atajos
        await pg.wait_for_timeout(100)
        v0 = await ev("()=>{ const d=document.getElementById('edPuntos'); return !!d && d.style.display!=='none' && getComputedStyle(d.querySelector('[data-p=editar]')).display!=='none'; }")
        await pg.click('#edPuntos [data-p=editar]'); await pg.wait_for_timeout(100)
        await pg.click('#edPuntos [data-p=todos]'); v1 = await ev("()=>window.__krCotas.puntos().length")
        await pg.click('#edPuntos [data-p=agrupar]'); v2 = await ev("()=>__T.edSelL().p.pts.filter(q=>q.g).length")
        await pg.click('#edPuntos [data-p=desagrupar]'); v3 = await ev("()=>__T.edSelL().p.pts.filter(q=>q.g).length")
        await pg.click('#edPuntos [data-p=ninguno]'); v4 = await ev("()=>window.__krCotas.puntos().length")
        await pg.click('#edPuntos [data-p=varios]')
        pv = await ev("""()=>{ const L=__T.edSelL(), r=document.getElementById('edBed').getBoundingClientRect(); return L.p.pts.slice(0,2).map(q=>{ const s=__T.edScr(__T.edL2D(L,q.x,q.y)); return [r.left+s.x, r.top+s.y]; }); }""")
        for q in pv: await pg.mouse.click(q[0], q[1])
        v5 = await ev("()=>window.__krCotas.puntos().length")
        await pg.click('#edPuntos [data-p=varios]'); await ev("()=>__T.edSetTool('move')")
        check('(1.69) ventanita «Puntos»: Editar puntos, Todos, Agrupar, Desagrupar, Ninguno y Elegir varios con botones', [v0, v1, v2, v3, v4, v5] == [True, 4, 4, 0, 0, 2], [v0, v1, v2, v3, v4, v5])
        # Restar con una esquina redondeada: el arco vuelve como arco con su R (no como muchos puntitos)
        rq = await ev("""()=>{ const L=__T.edSelL(); L.p.pts=window.__krCotas.redondear(L.p.pts,true,[1],__T.ED.ppi*5/25.4/L.s).pts; __T.edSetTool('move'); return L.id; }""")
        await ev("""()=>{ __T.edAddShape('ellipse'); const L=__T.edSelL(); L.sh.w=L.sh.h=60; L.x=1500; L.y=1500; }""")
        await ev("(i)=>__T.edToggleMulti(__T.edById(i))", rq); await ev("()=>__T.edBoolDo('minus')"); await pg.wait_for_timeout(900)
        ar = await ev("()=>{ const L=__T.edSelL(), P=L.p.pts; return [P.length, P.filter(q=>q.fr).length, Math.round(__T.pxMm((P.find(q=>q.fr)||{}).fR||0)*10)/10, (L.p.more||[]).length]; }")
        check('(1.69) Restar conserva el redondeo de una esquina (arco con su R)', ar == [5, 2, 5, 1], ar)
        # los lados junto a un redondeo se miden hasta la esquina virtual (como SolidWorks); al cambiarlos, el arco sigue con su R
        await pg.wait_for_timeout(150)
        lv = await ev("()=>{ const E=window.__krCotas.etiquetas(); return [E.filter(l=>l.k==='lado'&&l.ring===-1&&l.virt).length, E.filter(l=>l.k==='radio').length]; }")
        il = await ev("()=>{ const E=window.__krCotas.etiquetas(); let b=-1,m=0; E.forEach((l,i)=>{ if(l.k==='lado'&&l.virt&&l.px>m){m=l.px;b=i;} }); return b; }")
        wv0 = await ev("(i)=>Math.round(__T.pxMm(window.__krCotas.etiquetas()[i].px)*10)/10", il)
        await ev("(i)=>window.__krCotas.abrir(i)", il); await pg.fill('#edCotaIn', '60'); await pg.press('#edCotaIn', 'Enter'); await pg.wait_for_timeout(150)
        vv = await ev("()=>{ const L=__T.edSelL(), P=L.p.pts, b=__T.edInkBox(L); return [P.filter(q=>q.fr).length, Math.round(__T.pxMm((P.find(q=>q.fr)||{}).fR||0)*10)/10, Math.round(__T.pxMm(b.x1-b.x0)*10)/10]; }")
        check('(1.69) lados junto a un redondeo: medida hasta la esquina virtual, editable sin perder el arco', lv == [4, 1] and vv == [2, 5, 60], [lv, wv0, vv])
        # etiquetas que no se pisan; la ventanita «Puntos» no se sale del lienzo aunque se arrastre fuera
        sol = await ev("()=>{ const R=window.__krCotas.etiquetas().map(l=>l.r); let n=0; for(let i=0;i<R.length;i++) for(let j=i+1;j<R.length;j++){ const a=R[i], b=R[j]; if(a.x<b.x+b.w&&b.x<a.x+a.w&&a.y<b.y+b.h&&b.y<a.y+a.h) n++; } return [R.length, n]; }")
        tb = await ev("()=>{ const r=document.querySelector('#edPuntos [data-p=barra]').getBoundingClientRect(); return [r.left+20, r.top+8]; }")
        await pg.mouse.move(tb[0], tb[1]); await pg.mouse.down(); await pg.mouse.move(tb[0]-900, tb[1]-900, steps=4); await pg.mouse.up(); await pg.wait_for_timeout(100)
        den = await ev("()=>{ const a=document.getElementById('edPuntos').getBoundingClientRect(), b=document.getElementById('edBed').getBoundingClientRect(); return a.left>=b.left-1 && a.top>=b.top-1; }")
        check('(1.69) las etiquetas de las cotas no se pisan y la ventanita «Puntos» se queda dentro del lienzo', sol[0] > 3 and sol[1] == 0 and den, [sol, den])
        # MCP: redondeos y grupos en ver_diseno; cambiar_capa con redondear_esquina y grupo
        cid = await ev("()=>__T.ED.sel")
        m5 = await MM('cambiar_capa', {'id': cid, 'redondear_esquina': 3, 'radio_mm': 4})
        await ev("()=>{ const L=__T.edSelL(); L.p.pts.forEach((q,i)=>{ if(i===0||i===1) q.g=7; }); }")
        v5 = json.loads((await MM('ver_diseno', {}))['t']); c5 = [c for c in v5['capas_de_abajo_arriba'] if c.get('id') == cid][0]['cotas']
        m6 = await MM('cambiar_capa', {'id': cid, 'grupo': 7, 'grupo_ancho_mm': 30})
        m7 = await MM('cambiar_capa', {'id': cid, 'redondear_esquina': 'todas', 'radio_mm': 0})
        v7 = json.loads((await MM('ver_diseno', {}))['t']); c7 = [c for c in v7['capas_de_abajo_arriba'] if c.get('id') == cid][0]['cotas']
        check('(1.69) MCP: ver_diseno con redondeos y grupos; cambiar_capa con redondear_esquina, radio_mm y grupo',
              not m5['e'] and not m6['e'] and not m7['e'] and sorted(r['radio_mm'] for r in c5.get('redondeos', [])) == [4, 5] and len(c5.get('grupos', [])) == 1 and 'redondeos' not in c7,
              [m5['t'][:80], c5.get('redondeos'), c5.get('grupos'), m6['t'][:60], m7['t'][:60], c7.get('redondeos')])
        # rectángulo (forma) con esquinas redondeadas: tras dos «Restar» conserva sus 4 redondeos con su R
        rf = await ev("""async()=>{ __T.edAddShape('rect'); const L=__T.edSelL(); L.x=1000; L.y=1000; L.sh.w=1120; L.sh.h=800; L.sh.rad=30;
            for(let v=0;v<2;v++){ const b=__T.edSelL(); __T.edAddShape('rect'); const E=__T.edSelL(); E.sh.w=34; E.sh.h=640; E.sh.rad=0; E.x=900+v*100; E.y=1000; __T.edToggleMulti(b); await __T.edBoolDo('minus'); }
            const N=__T.edSelL(); return [N.p.pts.length, N.p.pts.filter(q=>q.fr).length, Math.round(N.p.pts.find(q=>q.fr)?.fR||0), (N.p.more||[]).length]; }""")
        check('(1.69) Restar en un rectángulo con esquinas redondeadas conserva sus 4 redondeos', rf == [8, 8, 120, 2], rf)
        # rejilla: con muchos agujeros solo se acota uno; un clic en otro lo cambia. Un polígono de 8 lados lo dice
        await ev("()=>__T.edSetTool('move')")
        await ev("""()=>{ const P=__T.edPt; __T.edAddShape('rect'); const L=__T.edSelL(); L.type='path'; delete L.sh; L.x=1000; L.y=1000;
            const R=(x,y,w,h)=>[P(x,y),P(x+w,y),P(x+w,y+h),P(x,y+h)];
            L.p={pts:R(-560,-400,1120,800),more:[...Array(13)].map((_,i)=>R(-440+i*68,-320,34,640)),closed:true,fill:{t:'solid',c1:'#d9532f',c2:'#000',c3:'#000',three:false,ang:0},sw:0,sc:'#000'};
            __T.edSyncProps(); __T.renderEdLayers(); __T.edDraw(); }""")
        await pg.wait_for_timeout(150)
        EJ = "()=>{ const E=window.__krCotas.etiquetas(), p=E.filter(l=>l.k==='pos'); return [p.length, p.length?p[0].ring:null]; }"
        rj1 = await ev(EJ)
        xy = await ev("()=>{ const L=__T.edSelL(), r=document.getElementById('edBed').getBoundingClientRect(), s=__T.edScr(__T.edL2D(L,-440+5*68+17,250)); return [r.left+s.x, r.top+s.y]; }")
        await pg.mouse.click(xy[0], xy[1]); await pg.wait_for_timeout(150)
        rj2 = await ev(EJ)
        # misma separación entre agujeros: Repartir (primero y último fijos), escribir el hueco, demasiado grande (no cambia) y MCP
        await ev("""()=>{ const L=__T.edSelL(); L.p.more.forEach((r,i)=>{ if(i>0&&i<12) r.forEach(q=>q.x+=(i%3)*9-9); }); __T.edDraw(); }"""); await pg.wait_for_timeout(100)
        HU = "()=>{ const L=__T.edSelL(), b=L.p.more.map(r=>[Math.min(...r.map(q=>q.x)),Math.max(...r.map(q=>q.x))]).sort((a,c)=>a[0]-c[0]), g=b.slice(1).map((c,i)=>c[0]-b[i][1]); return [+__T.pxMm(Math.min(...g)*L.s).toFixed(2), +__T.pxMm(Math.max(...g)*L.s).toFixed(2), Math.round(b[12][1]-b[0][0]), Math.round((b[0][0]+b[12][1])/2)]; }"
        hue_0 = await ev(HU); await pg.click('#edPuntos [data-p=repartir]'); await pg.wait_for_timeout(150); hue_1 = await ev(HU)
        async def hueco(v):
            i = await ev("()=>window.__krCotas.etiquetas().findIndex(l=>l.k==='hueco')"); await ev("(i)=>window.__krCotas.abrir(i)", i)
            await pg.fill('#edCotaIn', v); await pg.press('#edCotaIn', 'Enter'); await pg.wait_for_timeout(150); return await ev(HU)
        hue_2 = await hueco('3'); hue_3 = await hueco('50'); await pg.keyboard.press('Escape')
        hue_t = await ev("()=>window.__krCotas.etiquetas().filter(l=>l.k==='hueco').map(l=>l.txt)")
        hue_m = await MM('cambiar_capa', {'id': await ev("()=>__T.ED.sel"), 'hueco_agujeros': 2}); hue_4 = await ev(HU)
        check('(1.69) misma separación entre agujeros: Repartir, cota «hueco» y MCP', hue_0[0] != hue_0[1] and hue_1[0] == hue_1[1] and hue_1[2] == hue_0[2] and hue_2[:2] == [3, 3] and hue_2[3] == hue_1[3] and hue_3 == hue_2 and hue_t == ['12 huecos · 3 mm'] and not hue_m['e'] and hue_4[:2] == [2, 2], [hue_0, hue_1, hue_2, hue_3, hue_t, hue_m['t'][:60], hue_4])
        await ev("""()=>{ const P=__T.edPt, L=__T.edSelL(); L.p.more=[[...Array(8)].map((_,i)=>P(118*Math.cos(i*Math.PI/4),118*Math.sin(i*Math.PI/4)))]; __T.edDraw(); }""")
        await pg.wait_for_timeout(100)
        oc = await ev("()=>window.__krCotas.etiquetas().filter(l=>l.k==='agujero').map(l=>l.txt)")
        check('(1.69) rejilla: solo se acota un agujero y un clic en otro lo cambia; el polígono de 8 lados se distingue del círculo', rj1 == [2, 0] and rj2 == [2, 5] and len(oc) == 1 and oc[0].endswith('8 lados'), [rj1, rj2, oc])
        check('(1.69) grupo de puntos acotado como una caja: ancho y alto editables, sin los lados de dentro', gk == ['grupoh', 'grupow'] and gw == [80, 70] and gz == g0, [gk, gw, gz, g0])
        await ev("()=>__T.edSetTool('move')")
        check('(1.69) grupos de puntos: Ctrl+G agrupa, un clic elige el grupo, Ctrl+Mayús+G desagrupa', g1[0] == g1[1] == 4 and g2 == 4 and g3 == 0, [g1, g2, g3])
        check('(1.69) agujeros: Ø y distancia a las paredes, Centrar y por MCP; varios puntos con Ctrl+A / Ctrl+clic y flechas',
              sorted(h1) == ['agujero', 'posx', 'posy'] and ag.get('diametro_mm') == 15 and ag['arriba_mm'] == ag['abajo_mm'] and not m3['e']
              and ag3['a_la_izquierda_mm'] == 12 and p1 == n0 == 4 and p2 == 0 and p3 == 2 and w1 - w0 == 5,
              [h1, ag, m3['t'][:60], ag3, p1, n0, p2, p3, w0, w1])
        # (1.67) recortar el lienzo a mano y pegatina con borde liso
        await MM('nuevo_diseno', {'ancho_mm': 200, 'alto_mm': 150, 'descartar_cambios': True})
        await MM('anadir_forma', {'tipo': 'rectangulo', 'ancho_mm': 60, 'alto_mm': 30, 'x_mm': 120, 'y_mm': 90, 'color': '#d94f30'})
        await pg.click('#tabEd'); cid = await ev("()=>__T.ED.layers[0].id")
        pos = "(i)=>{ const b=__T.edInkBox(__T.edById(i)); return [Math.round(__T.pxMm(b.x0)), Math.round(__T.pxMm(b.y0))]; }"
        c0 = await ev(pos, cid)
        await pg.click('#edCropBtn'); await pg.wait_for_timeout(150)
        cb = await ev("()=>[!document.getElementById('edCropBar').hidden, document.getElementById('edCropBtn').getAttribute('aria-pressed')]")
        # arrastrar el tirador izquierdo 40 mm hacia dentro
        hw = await ev("()=>{ const P=__T.edCropPts(), r=document.getElementById('edBed').getBoundingClientRect(); return [r.left+P.h.w.x, r.top+P.h.w.y, __T.mmPx(40)*__T.ED.s]; }")
        await pg.mouse.move(hw[0], hw[1]); await pg.mouse.down(); await pg.mouse.move(hw[0] + hw[2] / 2, hw[1], steps=4); await pg.mouse.move(hw[0] + hw[2], hw[1], steps=4); await pg.mouse.up()
        csz = await ev("()=>document.getElementById('edCropSz').textContent")
        await pg.keyboard.press('Escape'); await pg.wait_for_timeout(100)
        c1 = await ev("()=>[__T.ED.crop, Math.round(__T.pxMm(__T.ED.W))]")
        await pg.click('#edCropBtn'); await pg.mouse.move(hw[0], hw[1]); await pg.mouse.down(); await pg.mouse.move(hw[0] + hw[2], hw[1], steps=6); await pg.mouse.up()
        await pg.click('#edCropOk'); await pg.wait_for_timeout(200)
        c2 = await ev("()=>[Math.round(__T.pxMm(__T.ED.W)), Math.round(__T.pxMm(__T.ED.H)), document.getElementById('edCropBar').hidden]")
        c3 = await ev(pos, cid)
        await ev("()=>__T.edUndo()"); c4 = await ev("()=>Math.round(__T.pxMm(__T.ED.W))"); c5 = await ev(pos, cid)
        await pg.click('#edCropBtn'); await pg.click('#edCropFit'); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(150)
        c6 = await ev("()=>[Math.round(__T.pxMm(__T.ED.W)), Math.round(__T.pxMm(__T.ED.H))]"); c7 = await ev(pos, cid)
        await ev("()=>__T.edUndo()")
        m5 = await MM('cambiar_lienzo', {'recortar_a_lo_dibujado': True, 'holgura_mm': 5}); c8 = await ev("()=>[Math.round(__T.pxMm(__T.ED.W)), Math.round(__T.pxMm(__T.ED.H))]")
        gc = await MM('guia', {'buscar': 'quitar el espacio sobrante del lienzo, recortarlo'})
        sk = await ev("""()=>{ const W=200,H=120,c=document.createElement('canvas'); c.width=W; c.height=H; const g=c.getContext('2d');
          g.fillStyle='#e0533a'; g.font='bold 90px sans-serif'; g.fillText('Kw',10,95); g.fillRect(150,30,6,70); g.fillRect(166,30,6,70);
          const r=__T.stkMake(g.getImageData(0,0,W,H).data,W,H,{n:3,line:4,border:5}), N=r.W*r.H, a=j=>r.d[j*4+3];
          let part=0; for(let j=0;j<N;j++) if(a(j)>0 && a(j)<255) part++;
          const seen=new Uint8Array(N), st=[]; const push=j=>{ if(a(j)===0 && !seen[j]){ seen[j]=1; st.push(j); } };
          for(let x=0;x<r.W;x++){ push(x); push((r.H-1)*r.W+x); } for(let y=0;y<r.H;y++){ push(y*r.W); push(y*r.W+r.W-1); }
          while(st.length){ const j=st.pop(), x=j%r.W; if(x>0) push(j-1); if(x<r.W-1) push(j+1); if(j>=r.W) push(j-r.W); if(j<N-r.W) push(j+r.W); }
          let holes=0; for(let j=0;j<N;j++) if(a(j)===0 && !seen[j]) holes++;
          return [part>20, holes]; }""")
        check('(1.67) recortar el lienzo a mano (tiradores, Esc, Aceptar, A lo dibujado, deshacer, MCP) sin mover las capas; pegatina con borde liso y sin huecos',
              cb == [True, 'true'] and csz.startswith('160 × 150') and c1 == [None, 200] and c2 == [160, 150, True] and c3 == [c0[0] - 40, c0[1]]
              and c4 == 200 and c5 == c0 and c6 == [60, 30] and c7 == [0, 0] and not m5['e'] and c8 == [70, 40]
              and '«Recortar el lienzo a mano»' in gc['t'].split('\n')[0] and sk == [True, 0],
              [cb, csz, c1, c2, c0, c3, c4, c5, c6, c7, m5['t'][:80], c8, gc['t'][:60], sk])
        # (1.66) nombres de capas, carpetas con color, candado de la proporción y pestañas sin letras pequeñas
        await MM('nuevo_diseno', {'ancho_mm': 150, 'alto_mm': 150, 'descartar_cambios': True})
        await MM('anadir_forma', {'tipo': 'rectangulo', 'ancho_mm': 100, 'alto_mm': 40, 'x_mm': 75, 'y_mm': 75, 'color': '#d94f30'})
        await MM('anadir_texto', {'texto': 'HOLA', 'x_mm': 75, 'y_mm': 75, 'ancho_mm': 60})
        ids = await ev("()=>__T.ED.layers.map(L=>L.id)")
        await pg.click('#tabEd'); await ev("()=>{ __T.ED.sel=null; __T.edSelChanged(); }")
        rowtx = lambda i: pg.locator(f'#edLayerList .edl2[data-id="{i}"] .tx')
        await rowtx(ids[0]).dblclick(); await pg.wait_for_timeout(150)
        inl = await pg.locator('#edLayerList input.edlname').count()
        await pg.keyboard.type('Base de madera'); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(150)
        await rowtx(ids[1]).dblclick(); await pg.wait_for_timeout(150)
        await pg.keyboard.type('xx'); await pg.keyboard.press('Escape'); await pg.wait_for_timeout(150)
        n1 = await ev("([a,b])=>[__T.edById(a).lname, __T.edById(b).lname||null, document.querySelector(`#edLayerList .edl2[data-id='${a}'] .tx`).textContent, __T.edById(b).t.text]", ids)
        await ev("([a,b])=>{ __T.edSelect(__T.edById(b)); __T.edPane('layer'); }", ids)
        await pg.fill('#edLName', 'Letras'); await pg.press('#edLName', 'Enter'); await pg.wait_for_timeout(150)
        n2 = await ev("([a,b])=>[__T.edById(b).lname, document.querySelector(`#edLayerList .edl2[data-id='${b}'] .kind`).textContent]", ids)
        m1 = await MM('cambiar_capa', {'id': ids[1], 'nombre': 'Saludo'}); m2 = await MM('ver_diseno')
        await MM('cambiar_capa', {'id': ids[1], 'nombre': ''}); n3 = await ev("([a,b])=>__T.edById(b).lname||null", ids)
        await ev("()=>__T.edUndo()"); n4 = await ev("([a,b])=>__T.edById(b).lname||null", ids)
        # carpeta con color
        await ev("([a,b])=>{ __T.ED.sel=b; __T.ED.msel=new Set([a]); __T.edFoldCreate(); }", ids)
        await pg.click('#edLayerList .edfold .fcbtn'); await pg.wait_for_timeout(150)
        await pg.click('.edfcpop .sw[title="Azul"]'); await pg.wait_for_timeout(150)
        f1 = await ev("([a,b])=>[__T.edById(a).foldCol, __T.edById(b).foldCol, document.querySelector('#edLayerList .edfold').classList.contains('fc'), !!document.querySelector('.edfcpop')]", ids)
        await pg.locator('#edLayerList .edfold .tx').dblclick(); await pg.wait_for_timeout(150)
        await pg.keyboard.type('Letrero'); await pg.keyboard.press('Enter'); await pg.wait_for_timeout(150)
        f2 = await ev("([a,b])=>[__T.edById(a).foldName, __T.edById(b).foldName]", ids)
        await ev("([a,b])=>{ const f=__T.edById(a).fold; __T.edFoldUndo(f); }", ids)
        f3 = await ev("([a,b])=>[__T.edById(a).foldCol||null, __T.edById(a).fold||null]", ids)
        # candado de la proporción: forma y texto
        await ev("([a,b])=>{ __T.edSelect(__T.edById(a)); __T.edPane('layer'); }", ids)
        r0 = await ev("()=>[document.getElementById('edRatio').getAttribute('aria-pressed'), document.getElementById('edRatio').disabled]")
        await pg.fill('#edPW', '80'); await pg.press('#edPW', 'Tab'); await pg.wait_for_timeout(150)
        mm = "(i)=>{ const b=__T.edInkBox(__T.edById(i)); return [Math.round(__T.pxMm(b.x1-b.x0)), Math.round(__T.pxMm(b.y1-b.y0))]; }"
        k1 = await ev(mm, ids[0])
        await pg.click('#edRatio'); await pg.wait_for_timeout(100)
        await pg.fill('#edPW', '120'); await pg.press('#edPW', 'Tab'); await pg.wait_for_timeout(150)
        k2 = await ev(mm, ids[0]); r1 = await ev("()=>[document.getElementById('edRatio').getAttribute('aria-pressed'), document.getElementById('edRatioTx').textContent]")
        await ev("([a,b])=>{ __T.edSelect(__T.edById(b)); }", ids); t0 = await ev(mm, ids[1])
        await pg.click('#edRatio'); await pg.fill('#edPH', str(t0[1] * 2)); await pg.press('#edPH', 'Tab'); await pg.wait_for_timeout(200)
        t1 = await ev(mm, ids[1]); ar = await ev("(i)=>__T.edById(i).ar||1", ids[1])
        rs = await ev("()=>!document.getElementById('edRatioReset').hidden")
        svg = await ev("async()=>(await __T.edBuildSvg()).svg.length>0")
        await pg.click('#edRatioReset'); await pg.wait_for_timeout(150)
        t2 = await ev(mm, ids[1]); ar2 = await ev("(i)=>__T.edById(i).ar||1", ids[1])
        m3 = await MM('cambiar_capa', {'id': ids[1], 'mantener_proporcion': False, 'ancho_mm': 50, 'alto_mm': 30}); t3 = await ev(mm, ids[1])
        tabs = await ev("()=>[...document.querySelectorAll('.mtabs .mtab')].map(b=>[b.querySelectorAll('small').length, !!b.title])")
        g6 = await MM('guia', {'buscar': 'cambiar el nombre a una capa'}); g7 = await MM('guia', {'buscar': 'quiero estirar una imagen y deformarla'})
        check('(1.66) nombres de capas (en la lista, en Capa y por el asistente), carpetas con color, candado de la proporción y pestañas con tooltip',
              inl == 1 and n1 == ['Base de madera', None, 'Base de madera', 'HOLA'] and n2 == ['Letras', 'Texto «HOLA»'] and 'nombre «Saludo»' in m1['t'] and not m1['e']
              and n3 is None and n4 == 'Saludo' and f1 == ['#3f8fd6', '#3f8fd6', True, False] and f2 == ['Letrero', 'Letrero'] and f3 == [None, None]
              and r0 == ['true', False] and k1 == [80, 32] and k2 == [120, 32] and r1 == ['false', 'Proporción libre']
              and t1[0] == t0[0] and abs(t1[1] - t0[1] * 2) <= 1 and ar > 1.5 and rs and svg and ar2 == 1 and abs(t2[0] - t0[0]) <= 1
              and not m3['e'] and t3 == [50, 30] and tabs == [[0, True]] * 4
              and '«Poner nombre y color a las capas»' in g6['t'].split('\n')[0] and 'proporción libre' in g7['t'].split('\n')[0],
              [inl, n1, n2, m1['t'][:80], n3, n4, f1, f2, f3, r0, k1, k2, r1, t0, t1, ar, rs, t2, ar2, m3['t'][:80], t3, tabs, g6['t'][:60], g7['t'][:60]])
        check('(1.63.1) Guía: receta «Agrupar capas en una carpeta» y los temas en las plantillas, y el asistente las encuentra',
              '«Agrupar capas en una carpeta»' in g4['t'].split('\n')[0] and '«Llavero, imán' in g5['t'].split('\n')[0] and 'Tema' in g5['t'], [g4['t'][:100], g5['t'][:100]])
        await pg.click('#tabEd')
        # (1.53) las preguntas son ventanas de la página y esperan la respuesta (en la app de Linux confirm() no esperaba y Abrir se bloqueaba)
        src = HTML.read_text(encoding='utf-8')
        import re as _re
        quedan = [m.group(0) for m in _re.finditer(r'(?<![\w.])(confirm|prompt)\(', src)]
        check('(1.53) no queda ningún confirm() ni prompt() del sistema', len(quedan) == 0, quedan[:5])
        await clear(); await add('#edAddText'); await pg.wait_for_timeout(200)
        await T("()=>{ window.__krAutoAsk=false; __T['(v=>edDirty=v)'](true); window.__opened=0; window.showOpenFilePicker=async()=>{ window.__opened++; throw new DOMException('x','AbortError'); }; }")
        await pg.click('#hNew'); await pg.wait_for_timeout(300)
        r1 = await T("()=>({abierta:document.getElementById('krAskDlg').open, capas:__T.ED.layers.length})")
        await pg.click('#krAskNo'); await pg.wait_for_timeout(200)
        r2 = await T("()=>({abierta:document.getElementById('krAskDlg').open, capas:__T.ED.layers.length})")
        await pg.click('#hOpen'); await pg.wait_for_timeout(300)
        r3 = await T("()=>({abierta:document.getElementById('krAskDlg').open, selector:window.__opened})")
        await pg.click('#krAskOk'); await pg.wait_for_timeout(300)
        r4 = await T("()=>({abierta:document.getElementById('krAskDlg').open, selector:window.__opened})")
        await pg.click('#hNew'); await pg.wait_for_timeout(300); await pg.click('#krAskOk'); await pg.wait_for_timeout(300)
        r5 = await T("()=>__T.ED.layers.length")
        txt = await T("()=>{ const p=krAsk('¿Cuántos ppp?',{input:true,def:'300'}); document.getElementById('krAskIn').value='600'; document.getElementById('krAskOk').click(); return p; }")
        await T("()=>{ window.__krAutoAsk=true; delete window.showOpenFilePicker; }")
        check('(1.53) «Nuevo» y «Abrir» con cambios sin guardar esperan la respuesta (Cancelar no borra; Abrir no saca la ventana de archivos hasta decir que sí)',
              r1 == {'abierta': True, 'capas': 1} and r2 == {'abierta': False, 'capas': 1} and r3 == {'abierta': True, 'selector': 0} and r4 == {'abierta': False, 'selector': 1} and r5 == 0 and txt == '600', [r1, r2, r3, r4, r5, txt])
        # (1.53) carpetas de capas
        await clear(); await add('#edAddText'); await pg.wait_for_timeout(200)
        await T("()=>__T.edPane('add')"); await pg.set_input_files('#edVecFile', str(FIX / 'adorno.svg')); await pg.wait_for_timeout(1500)
        await T("()=>{ __T.ED.sel=null; __T.ED.msel.clear(); __T.edSelChanged(); }")
        r1 = await T("""()=>{ const rows=[...document.querySelectorAll('#edLayerList .edl2')]; return {filas:rows.length, carpeta:rows.filter(r=>r.classList.contains('edfold')).map(r=>r.querySelector('.tx').textContent), dentro:rows.filter(r=>r.classList.contains('infold')).length,
          cuenta:document.getElementById('edLCount').textContent, mini:(()=>{ const c=document.querySelector('.edfold canvas'), d=c.getContext('2d').getImageData(0,0,64,64).data; let n=0; for(let i=3;i<d.length;i+=4) if(d[i]>0) n++; return n; })()}; }""")
        check('(1.53) lo importado llega en una carpeta recogida: una fila con su nombre y su miniatura (más la capa que ya había)', r1['filas'] == 2 and r1['carpeta'] == ['adorno'] and r1['dentro'] == 0 and r1['cuenta'] == '7 capas' and r1['mini'] > 200, r1)
        await pg.click('.edfold .nm'); await pg.wait_for_timeout(200)
        r2 = await T("()=>({sel:__T.edSelSet().length, carpeta:__T.edFoldOfSel()!==null, botones:[...document.querySelectorAll('#edLActs button')].map(b=>b.textContent)})")
        await pg.click('.edfold .foldbtn'); await pg.wait_for_timeout(200)
        r3 = await T("()=>({dentro:document.querySelectorAll('#edLayerList .infold').length, titulo:document.querySelector('.edfold .foldbtn').title})")
        await pg.locator('#edLayerList .infold').nth(2).click(); await pg.wait_for_timeout(200)
        r4 = await T("()=>({sel:__T.edSelSet().length, botones:[...document.querySelectorAll('#edLActs button')].map(b=>b.textContent)})")
        await pg.click('.edfold .foldbtn'); await pg.wait_for_timeout(200)
        r5 = await T("()=>document.querySelectorAll('#edLayerList .infold').length")
        check('(1.53) clic en la carpeta elige todo lo de dentro; su icono la despliega (flecha arriba para recoger) y dentro se elige una sola capa',
              r2['sel'] == 6 and r2['carpeta'] and 'Desplegar la carpeta' in r2['botones'] and 'Deshacer carpeta' in r2['botones'] and r3['dentro'] == 6 and r3['titulo'] == 'Recoger la carpeta'
              and r4['sel'] == 1 and 'Sacar de la carpeta' in r4['botones'] and r5 == 0, [r2, r3, r4, r5])
        # en el lienzo, con la carpeta recogida, un clic sobre el dibujo elige la carpeta entera y la arrastra junta
        r = await T("()=>{ const L=__T.ED.layers.find(A=>A.fold && A.p.fill.t!=='none'); const b=__T.edInkBox(L); return {id:L.id, x:(b.x0+b.x1)/2, y:(b.y0+b.y1)/2, xs:__T.ED.layers.filter(A=>A.fold).map(A=>A.x)}; }")
        await T("()=>{ __T.ED.sel=null; __T.ED.msel.clear(); __T.edSelChanged(); }")
        x, y = await scr(r['x'], r['y']); await pg.mouse.move(x, y); await pg.mouse.down(); await pg.mouse.move(x + 40, y, steps=4); await pg.mouse.up(); await pg.wait_for_timeout(300)
        r6 = await T("()=>({carpeta:__T.edFoldOfSel()!==null, xs:__T.ED.layers.filter(A=>A.fold).map(A=>A.x)})")
        dx = [round(b - a) for a, b in zip(r['xs'], r6['xs'])]
        check('(1.53) en el lienzo, un clic en el dibujo elige la carpeta recogida entera y se mueve junta', r6['carpeta'] and len(set(dx)) == 1 and dx[0] > 0, [r6['carpeta'], dx])
        # Al frente dentro de la carpeta; guardar, abrir y deshacer conservan la carpeta; Ctrl+G y Ctrl+Mayúsculas+G
        r = await T("""()=>{ const T=__T, M=T.edFoldMembers(T.ED.layers.find(A=>A.fold).fold), L=M[0]; T.ED.sel=L.id; T.ED.msel.clear(); T.edSelChanged(); T.edMoveEnd(L.id,true);
          const lay=T.ED.layers, ids=lay.map(A=>A.fold?'f':'s'); return {ultimaDeCarpeta:T.edFoldMembers(L.fold).slice(-1)[0].id===L.id, orden:ids.join('')}; }""")
        js = await T("()=>__T.edProjectJSON()")
        r7 = await ev("async(t)=>{ __T.ED.layers.length=0; await __T.edLoadProject(t,null); const L=__T.ED.layers; return {n:L.length, carpeta:[...new Set(L.filter(A=>A.fold).map(A=>A.foldName))]}; }", js)
        await T("()=>{ const T=__T; T.ED.sel=null; T.ED.msel.clear(); T.edSelChanged(); const s=T.ED.layers.find(A=>!A.fold); T.ED.sel=s.id; T.edSelChanged(); }")
        await pg.keyboard.press('Control+g'); await pg.wait_for_timeout(200)
        r8 = await T("()=>({carpetas:[...new Set(__T.ED.layers.filter(A=>A.fold).map(A=>A.foldName))].sort(), filas:document.querySelectorAll('#edLayerList .edfold').length})")
        await pg.keyboard.press('Control+Shift+g'); await pg.wait_for_timeout(200)
        r9 = await T("()=>document.querySelectorAll('#edLayerList .edfold').length")
        await T("()=>__T.edUndo()"); await pg.wait_for_timeout(200)
        r10 = await T("()=>document.querySelectorAll('#edLayerList .edfold').length")
        check('(1.53) «Al frente» no saca la capa de su carpeta; la carpeta se guarda y se abre; Ctrl+G crea una carpeta, Ctrl+Mayúsculas+G la deshace y Deshacer la devuelve',
              r['ultimaDeCarpeta'] and r['orden'] in ('sffffff', 'ffffffs') and r7['n'] == 7 and r7['carpeta'] == ['adorno'] and r8['carpetas'] == ['Carpeta 2', 'adorno'] and r8['filas'] == 2 and r9 == 1 and r10 == 2, [r, r7, r8, r9, r10])
        # duplicar la carpeta entera da otra carpeta
        await T("()=>{ const f=__T.ED.layers.find(A=>A.foldName==='adorno').fold; __T.edFoldSelect(f); __T.edDup(); }"); await pg.wait_for_timeout(200)
        r11 = await T("()=>[...new Set(__T.ED.layers.filter(A=>A.fold).map(A=>A.foldName))].sort()")
        check('(1.53) duplicar una carpeta entera hace otra carpeta', r11 == ['Carpeta 2', 'adorno', 'adorno (copia)'], r11)
        # (1.54) plantillas
        await clear(); await T("()=>__T.edPane('add')")
        await pg.click('#edTplBtn'); await pg.wait_for_timeout(200)
        r = await T("()=>({abierta:document.getElementById('tplDlg').open, tarjetas:[...document.querySelectorAll('.tplcard b')].map(b=>b.textContent)})")
        await pg.click('.tplcard[data-k=topper]'); await pg.wait_for_timeout(200)
        r2 = await T("()=>({campos:document.querySelectorAll('#tplForm .tplrow').length, nombre:document.getElementById('tplF_l1').value, pista:document.querySelector('.tplhint').textContent})")
        await pg.click('#tplMake'); await pg.wait_for_timeout(3000)
        r3 = await T("""()=>{ const T=__T, L=T.ED.layers, box=A=>{ const c=T.edCorners(A); return {x0:Math.min(...c.map(q=>q.x)),x1:Math.max(...c.map(q=>q.x)),y0:Math.min(...c.map(q=>q.y)),y1:Math.max(...c.map(q=>q.y))}; }, mm=v=>v*25.4/T.ED.ppi;
          const B=L.find(A=>/Base/.test(A.bname)), Le=L.find(A=>/Letras/.test(A.bname)), bb=box(B), bl=box(Le);
          return {cerrada:!document.getElementById('tplDlg').open, n:L.length, cortes:L.filter(A=>A.cut).length, carpeta:T.edFoldOfSel()!==null, nombre:L[0].foldName, letrasArriba:L.indexOf(Le)>L.indexOf(B),
            dentro: bl.x0>bb.x0 && bl.x1<bb.x1 && bl.y0>bb.y0 && bl.y1<bb.y1, ancho:Math.round(mm(bb.x1-bb.x0)), estaca:Math.round(mm(bb.y1-bl.y1)), colores:[B.p.fill.c1,Le.p.fill.c1],
            piezasBase:1+((B.p.more||[]).length), split:document.getElementById('edPairSplit').checked, lienzo:Math.round(mm(T.ED.W)) }; }""")
        check('(1.54) «Plantillas» abre la galería (topper, llavero, imán, adorno) y su formulario', r['abierta'] and r['tarjetas'] == ['Cake topper', 'Llavero', 'Imán de nevera', 'Pin de acrílico', 'Posavasos', 'Pendientes', 'Adorno de Navidad'] and r2['campos'] >= 14 and r2['nombre'] == 'Emilia' and '[o]' in r2['pista'], [r, r2])
        check('(1.54) el cake topper sale en dos piezas ✂ (base con estaca debajo, letras encima), en una carpeta, a su medida', r3['cerrada'] and r3['n'] == 2 and r3['cortes'] == 2 and r3['carpeta'] and r3['nombre'] == 'Topper «Emilia»' and r3['letrasArriba']
              and r3['dentro'] and 140 <= r3['ancho'] <= 160 and 85 <= r3['estaca'] <= 105 and r3['colores'] == ['#f2a5c0', '#ffffff'] and r3['piezasBase'] == 1 and r3['split'] and r3['lienzo'] >= r3['ancho'], r3)
        # exportar: cada pieza en su archivo
        await T("()=>{ window.__sv=[]; window.showSaveFilePicker=async o=>({name:o.suggestedName, async createWritable(){ let d0; return {write:async d=>{ d0=d; }, close:async()=>{ window.__sv.push([o.suggestedName, typeof d0==='string'?d0:(d0 && d0.text ? await d0.text() : '')]); }}; }}); __T.edPane('save'); }")
        await pg.click('#edPair'); await pg.wait_for_timeout(2500)
        r4 = await T("()=>({nombres:window.__sv.map(x=>x[0]), cortes:window.__sv.map(x=>(x[1].match(/<path /g)||[]).length), info:document.getElementById('edPairInfo').textContent})")
        await T("()=>{ delete window.showSaveFilePicker; }")
        check('(1.54) «Láser + eufyMake» con «Cada pieza en su archivo»: un SVG de corte por pieza (letras y base con estaca)', len(r4['nombres']) == 2 and all(n.endswith('_corte.svg') for n in r4['nombres']) and 'letras' in r4['nombres'][0] and 'base-con-estaca' in r4['nombres'][1] and r4['cortes'] == [1, 1] and '2 archivos' in r4['info'], r4)
        # editar la plantilla: cambia el nombre y rehace la pieza en el mismo sitio
        await T("()=>__T.edFoldSelect(__T.ED.layers[0].fold)")
        r5a = await T("()=>({botones:[...document.querySelectorAll('#edLActs button')].map(b=>b.textContent), x:__T.ED.layers.map(A=>A.x)})")
        await pg.click('#edLActs button:has-text("Editar la plantilla")'); await pg.wait_for_timeout(200)
        await pg.fill('#tplF_l1', 'Zara'); await pg.select_option('#tplF_pair', 'morado'); await pg.click('#tplMake'); await pg.wait_for_timeout(3000)
        r5 = await T("()=>({n:__T.ED.layers.length, nombre:__T.ED.layers[0].foldName, colores:__T.ED.layers.map(A=>A.p.fill.c1), v:__T.ED.layers[0].tpl.v.l1})")
        await T("()=>__T.edUndo()"); await pg.wait_for_timeout(300)
        r6 = await T("()=>__T.ED.layers[0].foldName")
        check('(1.54) «Editar la plantilla» rehace la pieza con los cambios (una sola vez Deshacer la devuelve)', 'Editar la plantilla' in r5a['botones'] and r5 == {'n': 2, 'nombre': 'Topper «Zara»', 'colores': ['#7b4fa0', '#e3d0f5'], 'v': 'Zara'} and r6 == 'Topper «Emilia»', [r5a['botones'], r5, r6])
        # llavero, imán y adorno
        res = {}
        for k in ['llavero', 'iman', 'adorno']:
            await clear(); await T("()=>__T.edPane('add')"); await pg.click('#edTplBtn'); await pg.click(f'.tplcard[data-k={k}]'); await pg.wait_for_timeout(150); await pg.click('#tplMake'); await pg.wait_for_timeout(2500)
            res[k] = await T("""()=>{ const T=__T, L=T.ED.layers, cut=L.filter(A=>A.cut), mm=v=>v*25.4/T.ED.ppi, c=T.edCorners(cut[0]), w=Math.max(...c.map(q=>q.x))-Math.min(...c.map(q=>q.x));
              return {tipos:L.map(A=>A.type), cortes:cut.length, agujeros:(cut[0].p.more||[]).length, ancho:Math.round(mm(w)), textos:L.filter(A=>A.type==='text').map(A=>A.t.text), carpeta:T.edFoldOfSel()!==null}; }""")
        # 3 mm de material alrededor de cada agujero (llavero de contorno, círculo con el agujero a la izquierda, bola, estrella y árbol)
        pared = {}
        for k, vals in [('llavero', {}), ('llavero', {'shape': 'circulo', 'hole': 'left'}), ('llavero', {'shape': 'rect', 'hole': 'left'}), ('adorno', {}), ('adorno', {'shape': 'estrella'}), ('adorno', {'shape': 'arbol'}), ('pendientes', {}), ('pendientes', {'shape': 'arco'})]:
            await clear()
            pared[k + '-' + (vals.get('shape') or 'base')] = await ev("""async(v)=>{ const W=window.__krTpl, T=W.TPLS[v.k], o={}; T.f.forEach(f=>o[f.k]=f.def); Object.assign(o,v.vals); await W.tplMake(v.k,o,null);
              const L=__T.ED.layers.find(A=>A.cut), mm=x=>x*25.4/__T.ED.ppi, rings=[L.p.pts,...(L.p.more||[])]; if(rings.length<2) return null; const ar=r=>{ let a=0; r.forEach((p,i)=>{ const q=r[(i+1)%r.length]; a+=p.x*q.y-q.x*p.y; }); return Math.abs(a); }; const hole=rings.slice().sort((a,b)=>ar(a)-ar(b))[0], others=rings.filter(r=>r!==hole);
              const cx=hole.reduce((s,q)=>s+q.x,0)/hole.length, cy=hole.reduce((s,q)=>s+q.y,0)/hole.length, r=Math.max(...hole.map(q=>Math.hypot(q.x-cx,q.y-cy)));
              const seg=(a,b)=>{ const dx=b.x-a.x, dy=b.y-a.y, t=Math.max(0,Math.min(1,((cx-a.x)*dx+(cy-a.y)*dy)/(dx*dx+dy*dy||1))); return Math.hypot(a.x+t*dx-cx,a.y+t*dy-cy); };
              let m=Infinity; others.forEach(out=>out.forEach((a,i)=>{ m=Math.min(m,seg(a,out[(i+1)%out.length])); })); return Math.round(mm(m-r)*10)/10; }""", {'k': k, 'vals': vals})
        check('(1.54) alrededor de cada agujero quedan al menos 3 mm de material', all(v is not None and v >= 2.9 for v in pared.values()), pared)
        check('(1.54) llavero (con agujero), imán (sin agujero) y adorno de Navidad (agujero, nombre y año): pieza ✂ + textos que siguen siendo texto',
              res['llavero']['cortes'] == 1 and res['llavero']['agujeros'] == 1 and res['llavero']['textos'] == ['Lucía'] and 'path' in res['llavero']['tipos'] and res['llavero']['carpeta']
              and res['iman']['agujeros'] == 0 and res['iman']['textos'] == ['Hogar'] and 58 <= res['iman']['ancho'] <= 62
              and res['adorno']['agujeros'] == 1 and len(res['adorno']['textos']) == 2 and 'Familia Pérez' in res['adorno']['textos'], res)
        # la regla de los 3 mm alrededor del agujero del llavero y el agujero de 4 mm
        # (1.55) pin, posavasos, pendientes, lote y segunda línea unida del topper
        mk = """async(v)=>{ const W=window.__krTpl, T=W.TPLS[v.k], o={}; T.f.forEach(f=>o[f.k]=f.def); Object.assign(o,v.vals||{}); return (await W.tplMake(v.k,o,null)).msg; }"""
        await clear(); await T("()=>__T.edPane('add')"); await pg.click('#edTplBtn'); await pg.wait_for_timeout(150)
        cards = await T("()=>[...document.querySelectorAll('.tplcard')].map(c=>c.dataset.k)"); await T("()=>document.getElementById('tplDlg').close()")
        info = {}
        for k, vals in [('pin', {}), ('posavasos', {}), ('pendientes', {}), ('pendientes', {'mode': 'calado'})]:
            await clear(); await ev(mk, {'k': k, 'vals': vals})
            info[k + ('-calado' if vals else '')] = await T("""async()=>{ const T=__T, L=T.ED.layers, cut=L.filter(A=>A.cut), mm=v=>Math.round(v*25.4/T.ED.ppi), R=await T.bqRegion(cut[0],new Set()), c=T.edCorners(cut[0]);
              return {capas:L.map(A=>A.bname||A.type), piezas:T.bsOuter(R).length, anillos:1+((cut[0].p.more||[]).length), ancho:mm(Math.max(...c.map(q=>q.x))-Math.min(...c.map(q=>q.x))), alto:mm(Math.max(...c.map(q=>q.y))-Math.min(...c.map(q=>q.y)))}; }""")
        check('(1.55) la galería tiene 7 plantillas: topper, llavero, imán, pin, posavasos, pendientes y adorno', cards == ['topper', 'llavero', 'iman', 'pin', 'posavasos', 'pendientes', 'adorno'], cards)
        check('(1.55) pin de 38 mm sin agujero; posavasos de 100 mm con borde, dibujo y dos líneas; pendientes: dos piezas con su agujero (y el dibujo calado, si se elige)',
              info['pin']['anillos'] == 1 and 37 <= info['pin']['ancho'] <= 39 and 99 <= info['posavasos']['ancho'] <= 101 and info['posavasos']['capas'] == ['Posavasos (corte) ✂', 'Borde', 'Dibujo', 'Frase', 'Segunda línea']
              and info['pendientes']['piezas'] == 2 and info['pendientes']['anillos'] == 4 and info['pendientes']['capas'] == ['Pendientes (corte) ✂', 'Dibujo'] and info['pendientes-calado']['anillos'] > 4 and info['pendientes-calado']['capas'] == ['Pendientes (corte) ✂'], info)
        # topper: la segunda línea en una pieza (con la barrita) o suelta
        piezas = {}
        for j2 in (True, False, 'solo'):
            await clear(); await ev(mk, {'k': 'topper', 'vals': {'j2': j2 is not False, 'icon': 'none', 'l1': 'Emilia', 'l2': '' if j2 == 'solo' else 'is one'}})
            piezas[j2] = await T("async()=>{ const L=__T.ED.layers.find(A=>/Letras/.test(A.bname)); return __T.bsOuter(await __T.bqRegion(L,new Set())).length; }")
        check('(1.55) topper: con «Segunda línea en una sola pieza», «is one» suma una sola pieza (suelta, varias)', piezas[True] == piezas['solo'] + 1 and piezas[False] > piezas[True], piezas)
        # nombres en lote
        await clear()
        msg = await ev(mk, {'k': 'llavero', 'vals': {'lote': 'Lucía\nMateo\n\nSofía'}})
        r = await T("""()=>{ const T=__T, F=[...new Set(T.ED.layers.map(A=>A.fold))], bx=F.map(f=>{ const M=T.edFoldMembers(f); let x0=1e9,x1=-1e9,y0=1e9,y1=-1e9; M.forEach(A=>T.edCorners(A).forEach(q=>{ x0=Math.min(x0,q.x); x1=Math.max(x1,q.x); y0=Math.min(y0,q.y); y1=Math.max(y1,q.y); })); return [x0,y0,x1,y1]; });
          let sola=true; for(let i=0;i<bx.length;i++) for(let j=i+1;j<bx.length;j++){ const a=bx[i], b=bx[j]; if(a[0]<b[2]&&b[0]<a[2]&&a[1]<b[3]&&b[1]<a[3]) sola=false; }
          const dentro=bx.every(b=>b[0]>=0&&b[1]>=0&&b[2]<=T.ED.W&&b[3]<=T.ED.H);
          return {carpetas:F.length, nombres:T.ED.layers.filter(A=>A.type==='text').map(A=>A.t.text), sinChocar:sola, dentro, lote:T.ED.layers.every(A=>A.tpl && A.tpl.v.lote==='')}; }""")
        check('(1.55) «Varios nombres»: una pieza por nombre (las líneas vacías no cuentan), cada una en su carpeta, sin pisarse y dentro del lienzo', r == {'carpetas': 3, 'nombres': ['Lucía', 'Mateo', 'Sofía'], 'sinChocar': True, 'dentro': True, 'lote': True} and '3 piezas' in msg, [r, msg])
        await clear(); await ev(mk, {'k': 'topper', 'vals': {'lote': 'Emilia\nZara'}})
        await T("()=>{ window.__sv=[]; window.showSaveFilePicker=async o=>({name:o.suggestedName, async createWritable(){ let d0; return {write:async d=>{ d0=d; }, close:async()=>{ window.__sv.push([o.suggestedName, typeof d0==='string'?d0:(d0 && d0.text ? await d0.text() : '')]); }}; }}); __T.edPane('save'); }")
        await pg.click('#edPair')
        try: await pg.wait_for_function('window.__sv.length>=2', timeout=30000)
        except Exception: pass
        await pg.wait_for_timeout(300)
        r = await T("()=>({nombres:window.__sv.map(x=>x[0]), copias:window.__sv.map(x=>(x[1].match(/<path /g)||[]).length), split:document.getElementById('edPairSplit').checked})")
        await T("()=>{ delete window.showSaveFilePicker; }")
        check('(1.55) dos toppers en lote se exportan en dos archivos: todas las letras juntas y todas las bases juntas', r['split'] and len(r['nombres']) == 2 and 'letras' in r['nombres'][0] and 'base-con-estaca' in r['nombres'][1], r)
        # (1.56) fondo con circulitos y vista previa 3D
        r = await T("()=>({rotulo:document.querySelector('#edViewSw > span').textContent, botones:[...document.querySelectorAll('#edViewSw .swb')].map(b=>[b.dataset.ev,b.getAttribute('aria-label'),getComputedStyle(b).borderRadius]), color:getComputedStyle(document.querySelector('#edViewSw .swb[data-ev=color]')).getPropertyValue('--swc').trim(), boton:document.getElementById('edPv3d').textContent.trim()})")
        await T("()=>{ const i=document.getElementById('edViewCol'); i.value='#123456'; i.dispatchEvent(new Event('input')); }")
        r2 = await T("()=>getComputedStyle(document.querySelector('#edViewSw .swb[data-ev=color]')).getPropertyValue('--swc').trim()")
        check('(1.56) abajo pone «Fondo» con circulitos (cuadros, blanco, negro y el color elegido) y el botón «Vista previa 3D»', r['rotulo'] == 'Fondo' and [x[0] for x in r['botones']] == ['check', 'white', 'black', 'color'] and all(x[2] == '50%' for x in r['botones']) and r2 == '#123456' and r['boton'] == 'Vista previa 3D', [r, r2])
        await clear(); await ev(mk, {'k': 'topper', 'vals': {}})
        await pg.click('#edPv3d'); await pg.wait_for_timeout(1500); await pg.select_option('#pvVer', 'tumbada'); await pg.wait_for_timeout(1500)
        r = await T("""()=>{ const P=window.__krPv.PV, cv=document.getElementById('pvCanvas'), gl=P.gl; window.__krPv.pvDraw();
          const w=cv.width, h=cv.height, px=new Uint8Array(4); gl.readPixels(Math.round(w/2),Math.round(h/2),1,1,gl.RGBA,gl.UNSIGNED_BYTE,px);
          const zs=P.pieces.map(p=>{ let a=Infinity,b=-Infinity; for(let i=2;i<p.m.pos.length;i+=3){ a=Math.min(a,p.m.pos[i]); b=Math.max(b,p.m.pos[i]); } return [Math.round(a*10)/10,Math.round(b*10)/10]; });
          return {abierta:document.getElementById('pv3dDlg').open, piezas:P.pieces.length, alturas:zs, colores:P.pieces.map(p=>p.col), msg:document.getElementById('pvMsg').textContent, centro:[...px]}; }""")
        await T("()=>{ document.getElementById('pvT').value=4; document.getElementById('pvT').dispatchEvent(new Event('change')); }"); await pg.wait_for_timeout(2000)
        r2 = await T("()=>window.__krPv.PV.zt")
        await pg.click('#pvClose')
        fondo = r['centro'][:3] == [237, 235, 230] or (abs(r['centro'][0] - 214) < 6 and abs(r['centro'][1] - 209) < 6)
        check('(1.56) la vista previa 3D del topper: 2 piezas apiladas (base 0–3 mm, letras 3–6 mm), con sus colores, y se ve algo en el centro; el grosor se puede cambiar',
              r['abierta'] and r['piezas'] == 2 and r['alturas'] == [[0, 3], [3, 6]] and r['colores'] == ['#f2a5c0', '#ffffff'] and 'apiladas' in r['msg'] and not fondo and abs(r2 - 8) < 0.01, [r, r2])
        await clear(); await add('#edAddText'); await pg.wait_for_timeout(300)
        await pg.click('#edPv3d'); await pg.wait_for_timeout(2000)
        r = await T("()=>({piezas:window.__krPv.PV.pieces.length, msg:document.getElementById('pvMsg').textContent})"); await pg.click('#pvClose')
        check('(1.56) sin línea de corte, la vista previa muestra la silueta del diseño y lo avisa', r['piezas'] == 1 and 'No hay línea de corte' in r['msg'], r)
        # (1.57) dibujos nuevos, temas, colocar en la plancha y plantilla de colocación
        r = await T("""()=>{ const W=window.__krTpl, out={}; W.TPL_ICONS.slice(1).forEach(([k])=>{ const R=W.tplIcon(k,500,500,200)||[]; out[k]=__T.bsOuter(R).length; }); return out; }""")
        sueltas = {k: v for k, v in r.items() if v != 1}
        check('(1.57) hay 24 dibujos y todos salen de una pieza (menos la huella, con sus 5 almohadillas)', len(r) == 24 and sueltas == {'huella': 5}, r)
        await clear(); await T("()=>__T.edPane('add')"); await pg.click('#edTplBtn'); await pg.click('.tplcard[data-k=topper]'); await pg.wait_for_timeout(150)
        await pg.select_option('#tplF_tema', 'boda'); await pg.wait_for_timeout(150)
        r = await T("()=>{ const v=['l2','pair','f1','f2','icon','iconLine','at'].map(k=>{ const e=document.getElementById('tplF_'+k); return e?e.value:null; }); const og=[...document.querySelectorAll('#tplF_icon optgroup')].map(g=>g.label); return {v, og}; }")
        await pg.select_option('#tplF_tema', 'navidad'); await pg.wait_for_timeout(150)
        r2 = await T("()=>({l2:document.getElementById('tplF_l2').value, icon:document.getElementById('tplF_icon').value})")
        # (1.60) letras y dibujos con muestra: la letra elegida se ve escrita con su letra; la rejilla de dibujos lleva una miniatura por dibujo
        await pg.click('#tplP_f1'); await pg.wait_for_timeout(200)
        rf = await T("()=>({n:document.querySelectorAll('#tplG_f1 .tplopt').length, fuentes:[...document.querySelectorAll('#tplG_f1 .tplopt .pks')].map(e=>e.style.fontFamily.replace(/[\"']/g,'')), texto:document.querySelector('#tplG_f1 .pks').textContent, oculto:getComputedStyle(document.getElementById('tplF_f1')).display})")
        await pg.click('#tplG_f1 .tplopt[data-v="Satisfy"]'); await pg.wait_for_timeout(150)
        await pg.click('#tplP_icon'); await pg.wait_for_timeout(200)
        ri = await T("()=>({n:document.querySelectorAll('#tplG_icon .tplopt').length, conDibujo:[...document.querySelectorAll('#tplG_icon .tplopt path')].filter(p=>p.getAttribute('d').length>40).length, grupos:[...document.querySelectorAll('#tplG_icon h4')].map(h=>h.textContent)})")
        await pg.click('#tplG_icon .tplopt[data-v="baston"]'); await pg.wait_for_timeout(150)
        await pg.fill('#tplF_l1', 'Martina'); await pg.wait_for_timeout(100)
        rv = await T("()=>({f1:document.getElementById('tplF_f1').value, icon:document.getElementById('tplF_icon').value, muestra:document.querySelector('#tplP_f1 .pks').textContent, rejilla:!!document.getElementById('tplG_icon')})")
        check('(1.60) letras con muestra (cada una escrita con su letra) y dibujos con miniatura; al elegir, el formulario toma el valor y la muestra sigue al nombre',
              rf['n'] == 6 and rf['fuentes'][:2] == ['Pacifico', 'Lobster'] and rf['oculto'] == 'none' and ri['n'] == 25 and ri['conDibujo'] == 24 and ri['grupos'] == ['Del tema «Navidad»', 'Todos']
              and rv == {'f1': 'Satisfy', 'icon': 'baston', 'muestra': 'Martina', 'rejilla': False}, [rf, ri, rv])
        await T("()=>document.getElementById('tplDlg').close()")
        check('(1.57) el tema rellena el formulario: boda → «Mr & Mrs», colores y letras de boda, anillos en el «&»; Navidad sin «o» → sin dibujo',
              r['v'] == ['Mr & Mrs', 'propios', 'Dancing Script', 'Cinzel', 'anillos', '2', '4'] and r['og'] == ['Del tema «Boda»', 'Todos'] and r2 == {'l2': 'Feliz Navidad', 'icon': 'none'}, [r, r2])
        await clear(); await ev(mk, {'k': 'topper', 'vals': {'lote': 'Emilia\nZara'}}); await ev(mk, {'k': 'llavero', 'vals': {'lote': 'Ana\nPedro\nLucas'}})
        await T("()=>{ __T.edPane('save'); document.getElementById('nsW').value=400; document.getElementById('nsH').value=300; document.getElementById('nsEnc').checked=false; }")
        await pg.click('#nsGo'); await pg.wait_for_timeout(2500)
        r = await T("""async()=>{ const G=await window.__krNest.nsGroups(), T=__T, mm=v=>Math.round(v*25.4/T.ED.ppi), B=G.map(g=>g.b);
          let solapes=0; for(let i=0;i<B.length;i++) for(let j=i+1;j<B.length;j++){ const a=B[i], b=B[j]; if(a.x0<b.x1-1&&b.x0<a.x1-1&&a.y0<b.y1-1&&b.y0<a.y1-1) solapes++; }
          const dentro=B.every(b=>b.x0>=0&&b.y0>=0&&b.x1<=T.ED.W+1&&b.y1<=T.ED.H+1), girados=T.ED.layers.filter(A=>A.foldName&&/Topper/.test(A.foldName)).every(A=>A.rot===90);
          return {piezas:G.length, solapes, dentro, girados, plancha:[mm(T.ED.W),mm(T.ED.H)], hoja:document.getElementById('edPairSheet').checked}; }""")
        check('(1.57) «Colocar en la plancha»: 5 piezas (2 toppers tumbados y 3 llaveros) sin pisarse, dentro de la plancha de 400 × 300 mm', r == {'piezas': 5, 'solapes': 0, 'dentro': True, 'girados': True, 'plancha': [400, 300], 'hoja': True}, r)
        r = await T("""async()=>{ const j=await window.__krNest.nsJig(), o=await __T.edPairBuild(), im=await createImageBitmap(o.png), vb=/viewBox="0 0 ([\d.]+) ([\d.]+)"/.exec(j.svg);
          return {huecos:j.n, rect:(j.svg.match(/<rect /g)||[]).length, ancho:+vb[1]===__T.ED.W && +vb[2]===__T.ED.H, png:[im.width===__T.ED.W, im.height===__T.ED.H]}; }""")
        check('(1.57) la plantilla de colocación tiene el borde de la plancha y un hueco por pieza, y con «Toda la plancha» la imagen mide lo mismo que la plantilla', r == {'huecos': 5, 'rect': 1, 'ancho': True, 'png': [True, True]}, r)
        await T("()=>{ document.getElementById('edPairSheet').checked=false; document.getElementById('nsEnc').checked=true; }")
        # (1.58) estilo pegatina: pocos colores, contorno oscuro, borde blanco y se puede quitar
        await pg.click('#tabBg'); await pg.wait_for_timeout(200)
        await ev(PNG_JS, [200, 160, "g.clearRect(0,0,200,160); g.fillStyle='#e9c46a'; g.beginPath(); g.arc(100,80,60,0,7); g.fill(); g.fillStyle='#e76f51'; g.fillRect(70,55,60,50); g.fillStyle='#2a9d8f'; g.fillRect(95,20,10,10);", 'bgFile'])
        await pg.wait_for_timeout(500); await T("()=>window.bgPane('img')")
        await T("()=>{ const s=document.getElementById('bgStkN'); s.value=3; s.dispatchEvent(new Event('input')); }")
        await pg.click('#bgStk', force=True); await pg.wait_for_function("/Estilo pegatina/.test(document.getElementById('bgToast').textContent)", timeout=60000)
        r = await T("""()=>{ const B=__T.BG, c=document.createElement('canvas'); c.width=B.W; c.height=B.H; const g=c.getContext('2d'); g.putImageData(new ImageData(new Uint8ClampedArray(B.src),B.W,B.H),0,0);
          const d=g.getImageData(0,0,B.W,B.H).data, cu=new Map(); let blanco=0, oscuro=0;
          for(let i=0;i<d.length;i+=4){ if(d[i+3]<255) continue; { const q=d[i]+','+d[i+1]+','+d[i+2]; cu.set(q,(cu.get(q)||0)+1); } if(d[i]===255&&d[i+1]===255&&d[i+2]===255) blanco++; if(d[i]+d[i+1]+d[i+2]<120) oscuro++; }
          const cx=B.W>>1; let ruta=[], ant='', tr=0;   // el color, en tramos de 4 px o más: los cantos van suavizados
          for(let y=0;y<B.H;y++){ const k=(y*B.W+cx)*4; const t=d[k+3]<255?'t':(d[k]===255&&d[k+1]===255&&d[k+2]===255)?'b':(d[k]+d[k+1]+d[k+2]<120)?'n':'c'; tr=(t===ant?tr+1:1); ant=t; if(tr>=(t==='c'?4:1) && ruta[ruta.length-1]!==t) ruta.push(t); }
          return {crece:B.W>200&&B.H>160, colores:[[233,195,106],[231,113,82],[59,160,140],[255,255,255],[28,26,23]].filter(C=>[...cu].some(([q,n])=>n>=8 && q.split(',').every((v,i)=>Math.abs(v-C[i])<=4))).length, blanco:blanco>0, oscuro:oscuro>0, ruta:ruta.slice(0,4).join(''), quitar:!document.getElementById('bgStkUndo').hidden}; }""")
        check('(1.58) estilo pegatina: 3 colores + contorno + blanco; de fuera adentro: transparente, borde blanco, contorno oscuro, color; la imagen crece para el borde',
              r == {'crece': True, 'colores': 5, 'blanco': True, 'oscuro': True, 'ruta': 'tbnc', 'quitar': True}, r)
        await pg.click('#bgStkUndo', force=True); await pg.wait_for_timeout(200)
        r = await T("()=>({tam:[__T.BG.W,__T.BG.H], boton:document.getElementById('bgStkUndo').hidden})")
        check('(1.58) «Quitar el estilo pegatina» deja la imagen como estaba', r == {'tam': [200, 160], 'boton': True}, r)
        await pg.click('#tabEd'); await pg.wait_for_timeout(200)
        # (1.40.1) qué capa está elegida y avisos cuando la fusión o el borde no se van a notar
        await clear(); await T("()=>__T.edPane('add')")
        await ev(PNG_JS, [2000, 2000, "g.fillStyle='#e8c9a8'; g.fillRect(0,0,2000,2000);", 'edFile']); await pg.wait_for_timeout(700)
        await add('[data-shape=ellipse]'); await T("()=>{ const L=__T.edSelL(); L.x=1000; L.y=1000; L.sh.w=L.sh.h=120; }")
        await T("()=>{ __T.ED.sel=__T.ED.layers[0].id; __T.edSelChanged(); __T.edPane('img'); }")
        badge = await pg.text_content('#edSelBadge')
        await T("()=>{ const s=document.getElementById('edBm'); s.value='difference'; s.dispatchEvent(new Event('change',{bubbles:true})); }"); await pg.wait_for_timeout(200)
        w1 = await pg.is_visible('#edBmWarn')
        await T("()=>{ __T.ED.sel=__T.ED.layers[1].id; __T.edSelChanged(); __T.edPane('img'); const s=document.getElementById('edBm'); s.value='color'; s.dispatchEvent(new Event('change',{bubbles:true})); }"); await pg.wait_for_timeout(200)
        w2 = await pg.is_visible('#edBmWarn')
        check('se ve qué capa está elegida, y avisa si la fusión va en una capa sin nada debajo', badge.startswith('Capa elegida:') and 'imagen' in badge and w1 and not w2, [badge, w1, w2])
        await T("()=>{ __T.ED.sel=__T.ED.layers[0].id; __T.edSelChanged(); __T.edPane('layer'); }")
        check('avisa si el borde no se va a notar (imagen que llena el lienzo)', await pg.is_visible('#edEdgeWarn'))
        # (1.41) máscaras: recorte maestro y «solo la de debajo» (sin IA)
        await clear(); await T("()=>{ const T=__T; T.ED.W=1200; T.ED.H=800; T.ED.ppi=300; T.edSyncCanvasUI(); T.edFit(); T.edPane('add'); }")
        await add('[data-shape=rect]'); await T("()=>{ const L=__T.edSelL(); L.x=600; L.y=400; L.sh.w=1100; L.sh.h=700; L.sh.fill.c1='#f2a541'; }")
        await add('[data-shape=rect]'); await T("()=>{ const L=__T.edSelL(); L.x=600; L.y=400; L.sh.w=300; L.sh.h=780; L.sh.fill.c1='#1f4e5f'; }")
        await add('[data-shape=ellipse]'); await T("()=>{ const L=__T.edSelL(); L.x=600; L.y=400; L.sh.w=L.sh.h=500; __T.edPane('layer'); }")
        await pg.select_option('#edClip', 'all'); await pg.wait_for_timeout(200)
        px = "(xy)=>{ const c=__T.edRender(false), d=c.getContext('2d').getImageData(xy[0],xy[1],1,1).data; return d[3]; }"
        r = [await ev(px, [600, 400]), await ev(px, [100, 400]), await ev(px, [600, 100])]
        check('recorte maestro: dentro se ve, fuera de su forma no se ve nada (en lo que se guarda)', r[0] == 255 and r[1] == 0 and r[2] == 0, r)
        await pg.select_option('#edClip', 'below'); await pg.wait_for_timeout(200)
        r = [await ev(px, [100, 400]), await ev(px, [600, 100])]
        check('«solo la de debajo»: recorta la capa de justo debajo y deja las otras', r[0] == 255 and r[1] == 255, r)
        r = await T("async()=>{ document.querySelector('input[name=edSvgMode][value=look]')?.click(); const o=await __T.edBuildSvg(); return (o.svg.match(/clip-path=\"url\(#kclip/g)||[]).length; }")
        check('en el SVG la máscara va como recorte (clipPath)', r == 1, r)
        await pg.select_option('#edClip', ''); await pg.wait_for_timeout(150)
        check('sin máscara se pinta como siempre', await ev(px, [600, 100]) == 255)
        pg.remove_listener('dialog', dlg2); await clear()

        print('1.46: el borde de una máscara (comer, difuminar) se aplica a lo que recorta')
        await clear(); await T("()=>{ const T=__T; T.ED.W=600; T.ED.H=400; T.ED.ppi=300; T.edSyncCanvasUI(); T.edFit(); T.edPane('add'); }")
        await add('[data-shape=ellipse]'); await T("()=>{ const L=__T.edSelL(); L.x=300; L.y=200; L.sh.w=L.sh.h=380; L.sh.fill.c1='#d94f30'; }")
        await add('[data-shape=rect]'); await T("()=>{ const L=__T.edSelL(); L.x=200; L.y=200; L.sh.w=200; L.sh.h=400; L.sh.fill.c1='#3f6fb3'; __T.edPane('layer'); }")
        await pg.select_option('#edClip', 'below'); await pg.wait_for_timeout(200)
        A2 = "(xy)=>{ const c=__T.edRender(false), d=c.getContext('2d').getImageData(xy[0],xy[1],1,1).data; return d[3]; }"
        hard = [await ev(A2, [298, 200]), await ev(A2, [302, 200])]
        await T("()=>{ const L=__T.edSelL(); __T.edFlush(); __T.edBefore(); __T.edFxSet(L,{fe:30}); __T.edFlush(); __T.edDraw(); }")
        soft = [await ev(A2, [250, 200]), await ev(A2, [285, 200]), await ev(A2, [298, 200]), await ev(A2, [302, 200])]
        check('máscara con «Difuminar»: el círculo de debajo se recorta con el borde suave (hacia dentro, como en las capas)', hard == [255, 0] and soft[0] > 240 and 100 < soft[1] < 245 and 0 < soft[2] < soft[1] and soft[3] == 0, [hard, soft])
        r = await T("async()=>{ document.querySelector('input[name=edSvgMode][value=look]')?.click(); const o=await __T.edBuildSvg(); return [(o.svg.match(/kclip/g)||[]).length>0, [...(o.notes||[])].join(' ')]; }")
        check('en el SVG sigue como recorte, y avisa de que ahí el borde va duro', r[0] and 'borde duro' in r[1], r)
        await clear()

        print('1.41.1: difuminar y desenfocar también donde el navegador no sabe (WebKit, la app de Linux)')
        BLUR_JS = """(soft)=>{ const T=__T; window.__krSoftBlur=soft; T.ED.layers.length=0; T.ED.W=600; T.ED.H=600; T.ED.ppi=300; T.edSyncCanvasUI();
          const q=(x,y)=>({x,y,ix:0,iy:0,ox:0,oy:0,smooth:false}), b={s:1,rot:0,fh:false,fv:false,op:100,vis:true,lock:false}, f=c=>({t:'solid',c1:c,c2:c,c3:'#000',three:false,ang:0});
          const sq=(r)=>[q(-r,-r),q(r,-r),q(r,r),q(-r,r)];
          T.ED.layers.push({...b,id:++T.ED.seq,type:'path',x:300,y:300,p:{pts:sq(290),closed:true,fill:f('#f2a541'),sw:0,sc:'#000'}});
          const P={...b,id:++T.ED.seq,type:'path',x:300,y:300,op:37,blend:'linear-burn',p:{pts:sq(100),closed:true,fill:f('#241f31'),sw:0,sc:'#000'}}; T.ED.layers.push(P);
          T.ED.layers.push({...b,id:++T.ED.seq,type:'path',x:300,y:300,clip:'all',p:{pts:sq(280),closed:true,fill:f('#fff'),sw:0,sc:'#000'}});
          const px=()=>{ const g=T.edRender(false).getContext('2d'); return [150,200,250].map(x=>g.getImageData(x,300,1,1).data[0]); };
          T.edFxSet(P,{fe:23}); const fe=px(); P.id=++T.ED.seq; T.edFxSet(P,{fe:0,bl:{t:'gauss',v:30,ang:0}}); const bl=px();
          const m=T.edMaskCanvas(100,40,[q(50,-10),q(110,-10),q(110,50),q(50,50)],(x,y)=>({x,y}),6), sel=m.getContext('2d').getImageData(47,20,1,1).data[3];
          window.__krSoftBlur=false; return {fe,bl,sel}; }"""
        nat = await ev(BLUR_JS, False); soft = await ev(BLUR_JS, True)
        borde = lambda v: v[0] > v[1] > v[2]   # de claro (fuera) a oscuro (dentro), pasando por en medio
        check('el desenfoque propio de la app (para WebKit) difumina y desenfoca igual que el del navegador',
              borde(soft['fe']) and borde(soft['bl']) and soft['sel'] > 0 and all(abs(a-c) <= 12 for k in ('fe','bl') for a,c in zip(nat[k], soft[k])) and abs(nat['sel']-soft['sel']) <= 15, [nat, soft])
        await clear()

        print('1.43: para imprenta (CMYK): ver cómo saldrá impreso y PDF CMYK con su perfil')
        await clear(); dlgc = lambda d: asyncio.ensure_future(d.accept()); pg.on('dialog', dlgc)
        await T("()=>{ const T=__T; T.ED.W=354; T.ED.H=236; T.ED.ppi=300; T.edSyncCanvasUI(); T.edFit(); T.edPane('add'); }")   # 30 × 20 mm
        await add('[data-shape=rect]'); await T("()=>{ const L=__T.edSelL(); L.x=177; L.y=118; L.sh.w=400; L.sh.h=300; L.sh.fill.c1='#0000ff'; }")
        await add('[data-shape=ellipse]'); await T("()=>{ const L=__T.edSelL(); L.x=100; L.y=118; L.sh.w=L.sh.h=120; L.sh.fill.c1='#d94f30'; __T.edFlush(); __T.edDraw(); __T.edPane('save'); }")
        await pg.click('#edCmykProof'); await pg.wait_for_selector('#edProof:not([hidden])', timeout=60000)
        tx = await pg.text_content('#edProofTx')
        check('«Ver cómo saldrá impreso» descarga una vez el motor y GRACoL y lo enseña', 'GRACoL' in tx and '%' in tx and sorted(COLOR_PEDIDOS) == ['GRACoL2013_CRPC6.icc', 'lcms.iife.js', 'lcms.wasm'], [tx, COLOR_PEDIDOS])
        b0 = await pg.locator('#edProofHold').bounding_box(); await pg.mouse.move(b0['x']+10, b0['y']+10); await pg.mouse.down()
        l1 = await pg.text_content('#edProofLbl'); await pg.mouse.up(); l2 = await pg.text_content('#edProofLbl')
        px = await ev("()=>Array.from(document.getElementById('edProofCv').getContext('2d').getImageData(300,30,1,1).data)")
        check('manteniendo pulsado se ve el original; el azul de pantalla sale más apagado impreso', l1.startswith('En pantalla') and l2.startswith('Impreso') and px[2] < 230 and px[0] > 20, [l1, l2, px])
        await pg.click('#edProofClose')
        await T("()=>{ window.__pdf=null; window.showSaveFilePicker=async o=>({name:o.suggestedName, async createWritable(){ return {write:async d=>{ window.__pdf={name:o.suggestedName,blob:d}; }, close:async()=>{}}; }}); }")
        await pg.click('#edCmykPdf'); await pg.wait_for_function("()=>window.__pdf", timeout=60000)
        r = await ev("async()=>{ const b=window.__pdf.blob, u=new Uint8Array(await b.arrayBuffer()); let s=''; for(let i=0;i<u.length;i+=8192) s+=String.fromCharCode(...u.subarray(i,i+8192)); return [window.__pdf.name, btoa(s)]; }")
        import pikepdf, warnings; warnings.simplefilter('ignore', DeprecationWarning)
        (pathlib.Path(tempfile.gettempdir()) / 'prueba_cmyk.pdf').write_bytes(base64.b64decode(r[1]))   # copia para mirarla con otros programas
        pdf = pikepdf.open(io.BytesIO(base64.b64decode(r[1]))); pgp = pdf.pages[0]; im = list(pgp.images.values())[0]
        oi = pdf.Root.OutputIntents[0]; icc = oi.DestOutputProfile.read_bytes(); raw = im.read_bytes()
        mb = [round(float(v), 2) for v in pgp.MediaBox]; w, h = int(im.Width), int(im.Height)
        cm = lambda x, y: list(raw[(y*w+x)*4:(y*w+x)*4+4])
        blue, red = cm(w-20, 20), cm(100, 118)
        okicc = icc == (COLOR_DIR / 'GRACoL2013_CRPC6.icc').read_bytes()
        check('el PDF CMYK: a medida real, imagen CMYK de 300 ppp y el perfil GRACoL dentro (intención de salida)',
              r[0].endswith('_cmyk.pdf') and mb == [0, 0, 84.96, 56.64] and str(im.ColorSpace) == '/DeviceCMYK' and (w, h) == (354, 236) and okicc and str(oi.S) == '/GTS_PDFX' and str(oi.OutputConditionIdentifier) == 'CGATS21_CRPC6',
              [r[0], mb, str(im.ColorSpace), w, h, okicc, str(oi.OutputConditionIdentifier)])
        check('los colores salen en tinta CMYK (azul ≈ C100 M80 Y0 K0; rojo sin cian)', blue[0] > 240 and blue[1] > 170 and blue[2] < 20 and red[0] < 30 and red[1] > 180 and red[2] > 180, [blue, red])
        await T("()=>{ __T.ED.ppi=150; window.__pdf=null; }")
        await pg.click('#edCmykPdf'); await pg.wait_for_function("()=>window.__pdf", timeout=60000)
        r = await ev("async()=>{ const u=new Uint8Array(await window.__pdf.blob.arrayBuffer()); let s=''; for(let i=0;i<u.length;i+=8192) s+=String.fromCharCode(...u.subarray(i,i+8192)); return btoa(s); }")
        pdf2 = pikepdf.open(io.BytesIO(base64.b64decode(r))); im2 = list(pdf2.pages[0].images.values())[0]
        check('con un lienzo de 150 ppp, el PDF se pinta a 300 ppp (letras y formas nítidas)', (int(im2.Width), int(im2.Height)) == (708, 472), [int(im2.Width), int(im2.Height)])
        await T("()=>{ __T.ED.ppi=300; }")
        await ev("""async(b64)=>{ const u=Uint8Array.from(atob(b64),c=>c.charCodeAt(0)), dt=new DataTransfer(); dt.items.add(new File([u],'MiImprenta.icc')); const i=document.getElementById('edCmykFile'); i.files=dt.files; i.dispatchEvent(new Event('change')); }""",
                 base64.b64encode((COLOR_DIR / 'SWOP2013C3_CRPC5.icc').read_bytes()).decode())
        await pg.wait_for_function("()=>document.getElementById('edCmykProf').value==='propio'", timeout=30000)
        n1 = len(COLOR_PEDIDOS); await T("()=>{ window.__pdf=null; }")
        await pg.click('#edCmykPdf'); await pg.wait_for_function("()=>window.__pdf", timeout=60000)
        r = await ev("async()=>{ const u=new Uint8Array(await window.__pdf.blob.arrayBuffer()); let s=''; for(let i=0;i<u.length;i+=8192) s+=String.fromCharCode(...u.subarray(i,i+8192)); return [btoa(s), document.getElementById('edCmykProf').selectedOptions[0].textContent]; }")
        pdf3 = pikepdf.open(io.BytesIO(base64.b64decode(r[0]))); icc3 = pdf3.Root.OutputIntents[0].DestOutputProfile.read_bytes()
        check('el perfil de la imprenta (.icc) se carga, se recuerda y va dentro del PDF, sin descargar nada', icc3 == (COLOR_DIR / 'SWOP2013C3_CRPC5.icc').read_bytes() and 'SWOP' in r[1] and len(COLOR_PEDIDOS) == n1, r[1])
        await ev("()=>{ const dt=new DataTransfer(); dt.items.add(new File([new Uint8Array(200).fill(7)],'roto.icc')); const i=document.getElementById('edCmykFile'); i.files=dt.files; i.dispatchEvent(new Event('change')); }")
        await pg.wait_for_timeout(600)
        check('un archivo que no es un perfil CMYK se rechaza con un aviso', 'perfil' in (await pg.text_content('#edToast')) and await T("()=>document.getElementById('edCmykProf').value") == 'propio', await pg.text_content('#edToast'))
        await T("()=>{ delete window.showSaveFilePicker; localStorage.removeItem('krafsti-perfil-propio'); localStorage.removeItem('krafsti-cmyk'); const s=document.getElementById('edCmykProf'); s.value='gracol'; s.dispatchEvent(new Event('change')); }")
        pg.remove_listener('dialog', dlgc); await clear()
        print('1.43.1: pulsar un botón de opciones no mueve la ventana entera')
        await T("()=>{ __T.edPane('save'); document.getElementById('eci-perc').closest('aside').scrollTop=600; }")
        await pg.click('label[for=eci-perc]'); await pg.wait_for_timeout(300)
        r = await ev("""()=>{ const fuera=[...document.querySelectorAll('.seg input')].filter(i=>{ const s=i.closest('.seg'); return i.offsetParent && i.offsetParent!==s; }).length, vistas=[...document.querySelectorAll('.seg input')].filter(i=>i.offsetParent).length;
            return [document.scrollingElement.scrollTop, fuera, vistas>0]; }""")
        check('«Perceptual» (y cualquier botón de opciones) no desplaza la ventana', r == [0, 0, True], r)
        await pg.click('label[for=eci-rel]')

        print('1.38: quitar el fondo con IA')
        if SIN_IA: print('  (saltada: --sin-ia o no está la carpeta ia/)')
        else:
            await pg.click('#tabBg')
            await ev(PNG_JS, [600, 400, "g.fillStyle='#fff'; g.fillRect(0,0,600,400); g.fillStyle='#d94f30'; g.beginPath(); g.arc(300,200,120,0,7); g.fill(); g.fillStyle='#1f4e5f'; g.beginPath(); g.arc(300,200,50,0,7); g.fill();", 'bgFile'])
            await pg.wait_for_timeout(600)
            await pg.click('#bgAI'); await pg.wait_for_timeout(400)
            check('la primera vez pide permiso para descargar', await pg.is_visible('#bgAIAsk'))
            await pg.click('#bgAINo'); check('«Ahora no» no descarga nada', await pg.is_hidden('#bgAIAsk') and not IA_PEDIDOS, IA_PEDIDOS)
            await pg.click('#bgAI'); await pg.wait_for_timeout(300); await pg.click('#bgAIYes')
            await pg.wait_for_function("document.getElementById('bgAIProg').hidden", timeout=600000)
            st = await pg.text_content('#bgToast')
            r = await T("()=>{ const B=__T.BG, at=(x,y)=>B.keep[y*B.W+x]; return {centro:at(300,200), aro:at(300,110), esquina:at(10,10), borde:at(590,390), donde:krIA.donde(), hilos:krIA.hilos()}; }")
            check('descarga una vez y quita el fondo', 'Fondo quitado con IA' in st and sorted(set(IA_PEDIDOS)) == ['isnet-krafsti.onnx', 'ort-wasm-simd-threaded.mjs', 'ort-wasm-simd-threaded.wasm', 'ort.wasm.min.js'], f'{st} · {sorted(set(IA_PEDIDOS))}')
            check('deja la figura y quita el fondo', r['centro'] > 200 and r['aro'] > 200 and r['esquina'] < 30 and r['borde'] < 30, r)
            check('la IA va en un hilo aparte (la ventana no se congela)', r['donde'] == 'hilo', r['donde'])
            await pg.click('#hUndo'); await pg.wait_for_timeout(300)
            check('se deshace como un paso', await T("()=>__T.BG.keep[10*__T.BG.W+10]") == 255)
            n0 = len(IA_PEDIDOS); await pg.reload(); await pg.wait_for_timeout(800)
            await pg.click('#tabBg')
            await ev(PNG_JS, [300, 300, "g.fillStyle='#fff'; g.fillRect(0,0,300,300); g.fillStyle='#2a9d8f'; g.fillRect(90,60,120,180);", 'bgFile'])
            await pg.wait_for_timeout(500); await pg.click('#bgAI'); await pg.wait_for_timeout(300)
            pide = await pg.is_visible('#bgAIAsk')
            await pg.wait_for_function("document.getElementById('bgAIProg').hidden", timeout=600000)
            st = await pg.text_content('#bgToast')
            check('después ya no pide ni descarga nada (queda guardado)', not pide and len(IA_PEDIDOS) == n0 and 'Fondo quitado con IA' in st, f'{pide} · {st}')
            await shot('ia_quitar_fondo')
            # (1.58) ampliar con IA (Real-ESRGAN compacto): pregunta antes de descargar, ×4 en un hilo, y lo transparente sigue transparente
            await pg.click('#tabBg'); await pg.wait_for_timeout(200)
            await ev(PNG_JS, [64, 48, "g.clearRect(0,0,64,48); g.fillStyle='#264653'; g.font='bold 30px sans-serif'; g.fillText('Kr',8,36);", 'bgFile'])
            await pg.wait_for_timeout(400); await T("()=>window.bgPane('img')")
            n0 = len(IA_PEDIDOS); await T("()=>{ window.__krAutoAsk=false; }")
            await pg.click('#bgAmp', force=True); await pg.wait_for_timeout(400)
            pregunta = await T("()=>{ const d=document.getElementById('krAskDlg'); return d&&d.open ? document.getElementById('krAskTx').textContent : ''; }")
            await pg.click('#krAskNo'); await pg.wait_for_timeout(200)
            check('(1.58) «Ampliar con IA» pregunta antes de descargar (y «no» no descarga nada)', 'MB' in pregunta and len(IA_PEDIDOS) == n0, pregunta)
            await T("()=>{ window.__krAutoAsk=true; }")
            await pg.click('#bgAmp', force=True)
            await pg.wait_for_function("/ampliada|No se pudo/.test(document.getElementById('bgToast').textContent)", timeout=600000)
            st = await pg.text_content('#bgToast')
            r = await T("()=>{ const B=__T.BG; return {tam:[B.W,B.H], esquina:B.src[3], donde:window.krAmp.donde('rapida')}; }")
            check('(1.58) amplía ×4 (64 × 48 → 256 × 192) en un hilo aparte, descarga solo el modelo nuevo y el fondo transparente sigue transparente',
                  r == {'tam': [256, 192], 'esquina': 0, 'donde': 'hilo'} and set(IA_PEDIDOS[n0:]) == {'realesr-animevideov3-x4.onnx'}, f'{r} · {st} · {IA_PEDIDOS[n0:]}')
            # (1.59) dibujo de líneas con IA (Informative Drawings): pregunta, descarga solo su modelo, va en un hilo, intensidad al momento, se deshace
            await ev(PNG_JS, [200, 150, "g.fillStyle='#fff'; g.fillRect(0,0,200,150); g.fillStyle='#2a6f97'; g.beginPath(); g.arc(100,75,45,0,7); g.fill(); g.fillStyle='#f4a261'; g.fillRect(85,60,30,30);", 'bgFile'])
            await pg.wait_for_timeout(400); await T("()=>window.bgPane('img')")
            n0 = len(IA_PEDIDOS); await T("()=>{ window.__krAutoAsk=false; }")
            await pg.click('#bgLin', force=True); await pg.wait_for_timeout(400)
            pregunta = await T("()=>{ const d=document.getElementById('krAskDlg'); return d&&d.open ? document.getElementById('krAskTx').textContent : ''; }")
            await pg.click('#krAskNo'); await pg.wait_for_timeout(200)
            check('(1.59) «Pasar a líneas» pregunta antes de descargar (y «no» no descarga nada)', 'MB' in pregunta and len(IA_PEDIDOS) == n0, pregunta)
            await T("()=>{ window.__krAutoAsk=true; document.getElementById('bgToast').textContent=''; }")
            await pg.click('#bgLin', force=True)
            await pg.wait_for_function("/Pasada a líneas|No se pudo/.test(document.getElementById('bgToast').textContent)", timeout=600000)
            st = await pg.text_content('#bgToast')
            cuenta = "()=>{ const B=__T.BG; let n=0; for(let i=3;i<B.src.length;i+=4) if(B.src[i]>128) n++; return n; }"
            r = await T("()=>{ const B=__T.BG; let n=0; for(let i=3;i<B.src.length;i+=4) if(B.src[i]>128) n++; return {tam:[B.W,B.H], esquina:B.src[3], tinta:n, donde:window.krLin.donde('fino'), deshacer:!document.getElementById('bgLinUndo').hidden}; }")
            check('(1.59) pasa a líneas en un hilo: el papel queda transparente, la figura con su contorno, y solo descarga su modelo',
                  r['tam'] == [200, 150] and r['esquina'] == 0 and 300 < r['tinta'] < 15000 and r['donde'] == 'hilo' and r['deshacer'] and IA_PEDIDOS[n0:] == ['lineas-estilo1.onnx'], f'{r} · {st} · {IA_PEDIDOS[n0:]}')
            await pg.fill('#bgLinK', '95'); await pg.dispatch_event('#bgLinK', 'input'); await pg.wait_for_timeout(400)
            mas = await T(cuenta)
            await pg.click('#bgLinUndo'); await pg.wait_for_timeout(300)
            r2 = await T("()=>{ const B=__T.BG; return {lin:!!B.lin, px:Array.from(B.src.slice(0,4)), centro:Array.from(B.src.slice((75*200+100)*4,(75*200+100)*4+3))}; }")
            check('(1.59) «Intensidad» pone más trazo sin volver a pasar la IA, y «Volver a la imagen» la deja como estaba',
                  mas > r['tinta'] and len(IA_PEDIDOS) == n0 + 1 and not r2['lin'] and r2['px'] == [255, 255, 255, 255] and r2['centro'] == [244, 162, 97], [r['tinta'], mas, r2])
            await pg.fill('#bgLinK', '50'); await pg.dispatch_event('#bgLinK', 'input')
            await pg.select_option('#bgStkSrc', 'fino'); await T("()=>{ document.getElementById('bgToast').textContent=''; }"); await pg.click('#bgStk', force=True)
            await pg.wait_for_function("/Estilo pegatina:|No se pudo/.test(document.getElementById('bgToast').textContent)", timeout=600000)
            st = await pg.text_content('#bgToast')
            check('(1.59) estilo pegatina con las líneas de dentro dibujadas por la IA', 'Estilo pegatina:' in st and len(IA_PEDIDOS) == n0 + 1, st)
            await pg.select_option('#bgStkSrc', ''); await pg.click('#bgStkUndo', force=True)
            # (1.60) tocar un objeto (SlimSAM): pregunta, mira la imagen una vez en el hilo, un toque marca el círculo y «Dejar solo lo marcado» quita lo demás
            await ev(PNG_JS, [240, 180, "g.fillStyle='#f4f1ea'; g.fillRect(0,0,240,180); g.fillStyle='#2a6f97'; g.beginPath(); g.arc(120,90,55,0,7); g.fill(); g.fillStyle='#e76f51'; g.fillRect(10,10,40,30);", 'bgFile'])
            await pg.wait_for_timeout(400); await T("()=>window.bgPane('tool')")
            n0 = len(IA_PEDIDOS); await T("()=>{ window.__krAutoAsk=false; }")
            await pg.click('label[for=bt-sam]'); await pg.wait_for_timeout(500)
            pregunta = await T("()=>{ const d=document.getElementById('krAskDlg'); return d&&d.open ? document.getElementById('krAskTx').textContent : ''; }")
            await pg.click('#krAskNo'); await pg.wait_for_timeout(200)
            check('(1.60) «Tocar objeto» pregunta antes de descargar (y «no» no descarga nada)', 'MB' in pregunta and len(IA_PEDIDOS) == n0, pregunta)
            await T("()=>{ window.__krAutoAsk=true; document.getElementById('bgToast').textContent=''; }")
            await pg.click('label[for=bt-wand]'); await pg.click('label[for=bt-sam]')
            await pg.wait_for_function("/Imagen lista|No se pudo/.test(document.getElementById('bgToast').textContent)", timeout=600000)
            st = await pg.text_content('#bgToast')
            pos = await T("()=>{ const c=document.getElementById('bgCanvas'), r=c.getBoundingClientRect(); return [r.left+r.width*120/240, r.top+r.height*90/180]; }")
            await pg.mouse.click(pos[0], pos[1]); await pg.wait_for_function("!document.getElementById('bgSamBtns').hidden", timeout=60000)
            r = await T("()=>{ const B=__T.BG, S=B.sam.sel, at=(x,y)=>S[y*B.W+x]; let n=0; for(const v of S) if(v>127) n++; return {centro:at(120,90), borde:at(120,40), fuera:at(5,170), rect:at(30,25), frac:+(n/S.length).toFixed(3), donde:window.krSam.donde()}; }")
            await pg.click('#bgSamKeep'); await pg.wait_for_timeout(300)
            r2 = await T("()=>{ const B=__T.BG, K=B.keep; return {centro:K[90*B.W+120], fuera:K[170*B.W+5], rect:K[25*B.W+30], deshacer:B.undo.length>0}; }")
            check('(1.60) un toque marca el círculo entero (sin el fondo ni el rectángulo), en un hilo, y «Dejar solo lo marcado» quita lo demás; solo descarga los dos modelos nuevos',
                  r['centro'] == 255 and r['borde'] == 255 and r['fuera'] == 0 and r['rect'] == 0 and 0.18 < r['frac'] < 0.26 and r['donde'] == 'hilo'
                  and r2 == {'centro': 255, 'fuera': 0, 'rect': 0, 'deshacer': True} and sorted(IA_PEDIDOS[n0:]) == ['sam-decoder.onnx', 'sam-encoder.onnx'], [r, r2, st, IA_PEDIDOS[n0:]])
            await pg.click('label[for=bt-wand]')
            # (1.61) MCP: recortar un objeto con puntos en mm y quitar el fondo con IA en una capa de imagen
            await pg.click('#tabEd')
            MM = lambda n, a={}: ev("async([n,a])=>{ const r=await window.__krafstiMCP.llamar(n,a); return {e:!!r.isError, t:(r.content||[]).map(c=>c.type==='text'?c.text:c.type).join('|')}; }", [n, a])
            await MM('nuevo_diseno', {'ancho_mm': 100, 'alto_mm': 75, 'descartar_cambios': True})
            b64 = await ev("()=>{ const c=document.createElement('canvas'); c.width=400; c.height=300; const g=c.getContext('2d'); g.fillStyle='#e9e4d8'; g.fillRect(0,0,400,300); g.fillStyle='#2a6f97'; g.beginPath(); g.arc(200,150,80,0,7); g.fill(); g.fillStyle='#e76f51'; g.fillRect(20,20,50,40); return c.toDataURL('image/png'); }")
            ai = await MM('anadir_imagen', {'base64': b64, 'ancho_mm': 100})
            iid = await ev("()=>__T.ED.layers.find(L=>L.type==='img').id")
            ro = await MM('recortar_objeto', {'id': iid, 'puntos': [{'x_mm': 50, 'y_mm': 37.5}]})
            ra = await ev("(id)=>{ const L=__T.edById(id), c=__T.EDSRC.get(L.src), d=c.getContext('2d').getImageData(0,0,400,300).data, a=(x,y)=>d[(y*400+x)*4+3]; return [a(200,150), a(45,40), a(5,290)]; }", iid)
            await MM('deshacer')
            qf = await MM('quitar_fondo', {'id': iid})
            rq = await ev("(id)=>{ const L=__T.edById(id), c=__T.EDSRC.get(L.src), d=c.getContext('2d').getImageData(0,0,400,300).data, a=(x,y)=>d[(y*400+x)*4+3]; return [a(200,150), a(5,290)]; }", iid)
            check('(1.61) MCP: con un punto en mm, «recortar_objeto» deja solo el círculo; «quitar_fondo» quita el fondo de la capa',
                  'centro en 50 × 37.5' in ai['t'] and not ro['e'] and '17 %' in ro['t'] and ra == [255, 0, 0] and not qf['e'] and rq[0] > 200 and rq[1] < 30, [ai, ro, ra, qf, rq])
            check('(1.63) MCP: «quitar_fondo» y «recortar_objeto» dejan el color del borde limpio (4 px)', 'borde limpio (4 px)' in ro['t'] and 'borde limpio (4 px)' in qf['t'], [ro['t'], qf['t']])
            # (1.63) relieve automático: calcula la profundidad en un hilo, descarga solo su modelo, y lo cercano sube
            await pg.click('#tabVec')
            await ev(PNG_JS, [320, 240, "const gr=g.createLinearGradient(0,0,0,240); gr.addColorStop(0,'#9cc3e0'); gr.addColorStop(0.5,'#dfe8ee'); gr.addColorStop(0.5,'#8a7a5a'); gr.addColorStop(1,'#5a4a30'); g.fillStyle=gr; g.fillRect(0,0,320,240); g.fillStyle='#c0392b'; g.beginPath(); g.arc(160,150,60,0,7); g.fill(); g.fillStyle='#fff'; g.beginPath(); g.arc(140,130,15,0,7); g.fill();", 'file'])
            await pg.wait_for_timeout(2500); await ev("()=>{ const r=document.getElementById('m-rel'); r.checked=true; r.dispatchEvent(new Event('change')); }"); await pg.wait_for_timeout(1500)
            n0 = len(IA_PEDIDOS); await ev("()=>{ document.getElementById('toast') && (document.getElementById('toast').textContent=''); }")
            await ev("()=>document.getElementById('relAIBtn').click()")
            await pg.wait_for_function("window.__T.S.depth || /No se pudo/.test((document.getElementById('toast')||{}).textContent||'')", timeout=600000)
            await pg.wait_for_timeout(600)
            r = await ev("""async()=>{ const S=__T.S, D=S.depth; if(!D) return null; const at=(x,y)=>D.d[Math.floor(y*D.h/240)*D.w+Math.floor(x*D.w/320)];
              const c=await __T.relHeightCanvas(320,240), g=c.getContext('2d').getImageData(0,0,320,240).data;
              return {tam:[D.w,D.h], bola:+at(160,170).toFixed(2), cielo:+at(160,15).toFixed(2), ai:+document.getElementById('relAI').value, en:!document.getElementById('relAI').disabled, donde:window.krDepth.donde()}; }""")
            check('(1.63) relieve automático: en un hilo, solo descarga su modelo; la bola sale más cerca que el cielo y «Cuánto manda la IA» queda al 70 %',
                  r and r['donde'] == 'hilo' and IA_PEDIDOS[n0:] == ['profundidad.onnx'] and r['bola'] > r['cielo'] + 0.2 and r['ai'] == 70 and r['en'], [r, IA_PEDIDOS[n0:]])
            # (1.64) un solo hilo para todas las IA, que se cierra solo tras un rato sin usarse
            r = await ev("""async()=>{ const a=krMotor.abierto(); window.KRAFSTI_IA_REPOSO=1500; await krDepth.profundidad(document.createElement('canvas'),null);
              await new Promise(r=>setTimeout(r,2500)); const b=krMotor.abierto(); const t0=performance.now(); await krDepth.profundidad(document.createElement('canvas'),null);
              const s=(performance.now()-t0)/1000, c=krMotor.abierto(); delete window.KRAFSTI_IA_REPOSO; return {a,b,c,s:+s.toFixed(1),n:window.__krHilos||0}; }""")
            check('(1.64) motor de IA compartido: un solo hilo, se cierra tras el reposo y vuelve a abrirse solo al usarlo', r['a'] and not r['b'] and r['c'], r)
            await pg.click('#tabEd'); await pg.wait_for_timeout(200)
            # (1.41) pieza escaneada: un PNG de 300 ppp con una pieza de 40 × 80 mm con un agujero de 8 mm
            await pg.click('#tabEd'); await clear(); dlg3 = lambda d: asyncio.ensure_future(d.accept()); pg.on('dialog', dlg3)
            await T("()=>__T.edPane('add')"); await pg.set_input_files('#edScanFile', str(FIX / 'escaneo_prueba.png'))
            await pg.wait_for_function("/Pieza de|No se pudo/.test(document.getElementById('edScanInfo').textContent)", timeout=600000)
            info = await pg.text_content('#edScanInfo')
            r = await T("()=>{ const L=__T.ED.layers, M=L.find(x=>x.clip), R=L.find(x=>x.ref), b=__T.edInkBox(M); return {mm:[+((b.x1-b.x0)*25.4/__T.ED.ppi).toFixed(1), +((b.y1-b.y0)*25.4/__T.ED.ppi).toFixed(1)], agujeros:(M.p.more||[]).length, ref:!!(R&&R.lock), corte:!!M.cut}; }")
            check('pieza escaneada: lee los 300 ppp, saca la silueta a medida real con su agujero', abs(r['mm'][0]-40) <= 0.8 and abs(r['mm'][1]-80) <= 0.8 and r['agujeros'] == 1 and r['ref'] and r['corte'] and '300 ppp' in info, f"{r} · {info}")
            r = await T("()=>{ const c=__T.edRender(false); return __T.ED.layers.some(x=>x.ref) && c.getContext('2d').getImageData(0,0,c.width,c.height).data.every((v,i)=>i%4!==3||v===0); }")
            check('el escaneo de referencia no sale en lo que se guarda', r)
            pg.remove_listener('dialog', dlg3); await clear()

        # ---------- (1.72) Convertir ----------
        print('Convertir'); import base64 as _b64, io as _io2, zipfile as _zip, pikepdf as _pk
        from PIL import Image as _Im
        async def espera():
            await pg.wait_for_function("()=>{ const L=__T.CV.items; return L.length && L.every(i=>i.out||i.err); }", timeout=60000)
        B64 = "async b=>{ const u=new Uint8Array(await b.arrayBuffer()); let s=''; for(let i=0;i<u.length;i+=8000) s+=String.fromCharCode(...u.subarray(i,i+8000)); return btoa(s); }"
        async def sal(k=0): return _b64.b64decode(await ev("async()=>await (" + B64 + ")(__T.CV.items[%d].out.blob)" % k))
        await clear(); await pg.click('#tabConv')
        await pg.set_input_files('#cFile', files=[{'name': 'IMG_0001.HEIC', 'mimeType': '', 'buffer': (FIX / 'iphone.heic').read_bytes()}, {'name': 'IMG_0002.heic', 'mimeType': 'image/heic', 'buffer': (FIX / 'iphone.heic').read_bytes()}])
        await pg.wait_for_function("()=>__T.CV.items.length===2 || document.getElementById('krAskDlg').open", timeout=30000)
        if await ev("()=>document.getElementById('krAskDlg').open"): await ev("()=>document.querySelector('#krAskDlg .primary').click()")
        await pg.wait_for_function("()=>__T.CV.items.length===2", timeout=30000); await pg.click('[data-cv=iphone]'); await espera(); i = _Im.open(_io2.BytesIO(await sal())); i.load()
        r = await ev("()=>({n:__T.CV.items.map(i=>i.out&&i.out.name),err:__T.CV.items.map(i=>i.err),txt:document.querySelector('.cinfo').textContent})"); q = i.convert('RGB').getpixel((100, 100)), i.convert('RGB').getpixel((600, 100))
        check('(1.72) HEIC de iPhone a JPG: colores y medida bien, avisa de la ubicación y la quita; el lector se baja una vez', r['n'] == ['IMG_0001.jpg', 'IMG_0002.jpg'] and i.format == 'JPEG' and i.size == (640, 480) and q[0][0] > 190 and q[1][2] > 170 and 'ubicación' in r['txt'] and b'Exif' not in await sal() and sorted(HEIC_PEDIDOS) == ['libheif.js', 'libheif.wasm'], [r, i.size, q, HEIC_PEDIDOS])
        r = _zip.ZipFile(_io2.BytesIO(_b64.b64decode(await ev("async()=>await (" + B64 + ")(await __T.cvZip(__T.CV.items.map(i=>({out:{...i.out,name:'a.jpg'}}))))")))); check('(1.72) .zip con todos, sin nombres repetidos', r.namelist() == ['a.jpg', 'a (2).jpg'] and r.testzip() is None, r.namelist())
        await pg.click('#cClear'); GPS = {'name': 'foto.jpg', 'mimeType': 'image/jpeg', 'buffer': (FIX / 'con_gps.jpg').read_bytes()}
        await pg.set_input_files('#cFile', files=[GPS]); await espera(); d = await sal(); i = _Im.open(_io2.BytesIO(d)); r = await ev("()=>[__T.CV.items[0].out.name,__T.CV.items[0].gps]")
        check('(1.72) JPG: sin GPS ni Exif, conserva sus 240 ppp y no pisa el original', not i.getexif() and b'Prueba' not in d and round(i.info['dpi'][0]) == 240 and r == ['foto_convertida.jpg', True], [r, i.info.get('dpi')])
        ruido = _Im.effect_noise((2400, 1800), 90).convert('RGB'); bf = _io2.BytesIO(); ruido.save(bf, 'JPEG', quality=97); await pg.click('#cClear')
        await pg.set_input_files('#cFile', files=[{'name': 'grande.jpg', 'mimeType': 'image/jpeg', 'buffer': bf.getvalue()}]); await pg.fill('#cPeso', '0.5'); await espera(); d = await sal(); i = _Im.open(_io2.BytesIO(d)); i.load()
        check('(1.72) peso máximo: de %.1f MB a menos de 0,5' % (len(bf.getvalue()) / 1048576), 100000 < len(d) <= 524288 and abs(i.width / i.height - 4 / 3) < 0.01, [len(d), i.size]); await pg.fill('#cPeso', '')
        await pg.click('#cClear'); lo = _Im.new('RGBA', (301, 150), (0, 0, 0, 0)); lo.paste((210, 40, 40, 255), (0, 0, 150, 150)); lo.paste((30, 90, 200, 255), (150, 0, 250, 150)); bf = _io2.BytesIO(); lo.save(bf, 'PNG'); await pg.set_input_files('#cFile', files=[{'name': 'logo.png', 'mimeType': 'image/png', 'buffer': bf.getvalue()}]); await pg.fill('#cPpp', '300'); res = {}
        for f in ('tiff', 'bmp', 'gif', 'ico', 'webp', 'png'):
            await pg.click('label[for=cf-%s]' % f); await espera(); i = _Im.open(_io2.BytesIO(await sal())); fm = i.format; tam = i.size; dp = i.info.get('dpi'); ico = sorted(i.info.get('sizes', [])) if f == 'ico' else None; i.load(); i = i.convert('RGBA'); w = i.width; m = i.height // 2; res[f] = [fm, tam, i.getpixel((w // 4, m)), i.getpixel((int(w * .65), m)), i.getpixel((w - 3, m)), dp and round(float(dp[0])), ico and len(ico)]
        ok = all(abs(v[2][0] - 210) < 12 and v[2][1] < 60 and abs(v[3][2] - 200) < 12 for v in res.values()) and [res[k][0] for k in ('tiff', 'bmp', 'gif', 'ico')] == ['TIFF', 'BMP', 'GIF', 'ICO'] and all(res[k][1] == (301, 150) for k in ('tiff', 'bmp', 'gif', 'png')) and all(res[k][4][3] == 0 for k in ('tiff', 'gif', 'ico', 'webp', 'png')) and res['bmp'][4][:3] == (255, 255, 255) and [res[k][5] for k in ('tiff', 'bmp', 'png')] == [300, 300, 300] and res['ico'][6] == 6
        check('(1.72) TIFF, BMP, GIF, ICO, WEBP y PNG se abren bien fuera: colores, transparencia y ppp', ok, res)
        await pg.fill('#cPpp', ''); await pg.click('#cClear'); ft = _Im.open(FIX / 'con_gps.jpg'); bf = _io2.BytesIO(); ft.save(bf, 'PNG'); await pg.click('label[for=cf-gif]'); await pg.set_input_files('#cFile', files=[{'name': 'f.png', 'mimeType': 'image/png', 'buffer': bf.getvalue()}]); await espera(); i = _Im.open(_io2.BytesIO(await sal())).convert('RGB'); px = _Im.effect_noise((900, 700), 80).convert('RGB'); bf = _io2.BytesIO(); px.save(bf, 'PNG'); await pg.set_input_files('#cFile', files=[{'name': 'r.png', 'mimeType': 'image/png', 'buffer': bf.getvalue()}]); await espera(); j = _Im.open(_io2.BytesIO(await sal(1))).convert('RGB'); dif = sum(abs(a - b) for a, b in zip(j.tobytes()[::97], px.tobytes()[::97])) / len(j.tobytes()[::97]); check('(1.72) GIF de una foto difícil: bien leído de principio a fin', i.size == (640, 480) and j.size == (900, 700) and dif < 12, dif)
        await pg.click('#cClear'); await pg.set_input_files('#cFile', files=[GPS, {'name': 'alta.png', 'mimeType': 'image/png', 'buffer': (lambda b: (_Im.new('RGB', (300, 500), (20, 140, 60)).save(b, 'PNG'), b.getvalue())[1])(_io2.BytesIO())}]); await pg.click('[data-cv=unpdf]'); await espera(); await pg.select_option('#cHoja', 'carta'); await espera(); await ev("()=>__T.CV.items[1].card.querySelectorAll('.cact button')[1].click()")
        pd = _pk.open(_io2.BytesIO(_b64.b64decode(await ev("async()=>await (" + B64 + ")(await __T.cvPdfTodo())")))); r = [[float(v) for v in x.MediaBox] for x in pd.pages]; t = await pg.text_content('#cAll')
        check('(1.72) fotos en un PDF tamaño Carta, giradas según la foto y en el orden cambiado', r == [[0, 0, 612, 792], [0, 0, 792, 612]] and '2 páginas' in t and not pd.check_pdf_syntax() if hasattr(pd, 'check_pdf_syntax') else r == [[0, 0, 612, 792], [0, 0, 792, 612]] and '2 páginas' in t, [r, t])
        await pg.click('#cClear'); await pg.set_input_files('#cFile', files=[{'name': 'folleto.pdf', 'mimeType': 'application/pdf', 'buffer': (FIX / 'tres_paginas.pdf').read_bytes()}]); await pg.wait_for_function("()=>document.getElementById('pdfDlg').open || document.getElementById('krAskDlg').open")
        if await ev("()=>document.getElementById('krAskDlg').open"): await ev("()=>document.querySelector('#krAskDlg .primary').click()"); await pg.wait_for_selector('#pdfDlg[open]')
        r0 = [await pg.text_content('#pdfOk'), await pg.is_visible('#pdfModo')]; await pg.click('#pdfPags [data-n="2"]'); await pg.click('#pdfOk'); await pg.click('[data-cv=paginas]'); await espera(); i = _Im.open(_io2.BytesIO(await sal(1))); r = await ev("()=>__T.CV.items.map(i=>i.out.name)")
        check('(1.72) PDF a imágenes, eligiendo páginas', r0 == ['Traer 3 páginas', False] and r == ['folleto_pag1.jpg', 'folleto_pag3.jpg'] and abs(i.width - 600 / 72 * 198) < 2 and round(i.info['dpi'][0]) == 198, [r0, r, i.size, i.info.get('dpi')])
        await pg.click('#cClear'); await pg.set_input_files('#cFile', files=[{'name': 'rota.heic', 'mimeType': '', 'buffer': b'nada'}, {'name': 'd.svg', 'mimeType': 'image/svg+xml', 'buffer': b'<svg xmlns="http://www.w3.org/2000/svg" width="50mm" height="25mm" viewBox="0 0 2 1"><rect width="1" height="1" fill="#0a0"/></svg>'}]); await pg.click('label[for=cf-png]'); await espera(); r = await ev("()=>__T.CV.items.map(i=>[i.err,i.out&&i.out.W,i.out&&i.out.ppp])"); check('(1.72) una dañada avisa y no para a las demás; el SVG sigue saliendo a su medida', 'HEIC' in r[0][0] and r[1][0] == '' and abs(r[1][1] - 50 / 25.4 * 198) < 2 and r[1][2] == 198, r)
        await pg.click('#cClear'); await pg.click('#tabEd'); await pg.set_input_files('#edFile', files=[{'name': 'IMG.HEIC', 'mimeType': '', 'buffer': (FIX / 'iphone.heic').read_bytes()}]); await pg.wait_for_function("()=>__T.ED.layers.length===1", timeout=20000); r = await ev("()=>{ const L=__T.ED.layers[0], C=__T.EDSRC.get(L.src); return [L.name,C.width||C.naturalWidth]; }"); check('(1.72) una HEIC se abre directamente en Componer', r[0].startswith('IMG') and r[1] == 640, r)
        await clear(); FI = {k: _b64.b64encode((FIX / n).read_bytes()).decode() for k, n in {'/f/IMG_1.heic': 'iphone.heic', '/f/foto.jpg': 'con_gps.jpg', '/f/folleto.pdf': 'tres_paginas.pdf'}.items()}
        r = await pg.evaluate("""async F=>{ const A0=window.__krafstiApp, G={}, by=s=>{ const b=atob(s),u=new Uint8Array(b.length); for(let i=0;i<b.length;i++) u[i]=b.charCodeAt(i); return u; }, M=async(n,a)=>{ const q=await window.__krafstiMCP.llamar(n,a); return [!!q.isError,q.content.map(c=>c.text||'').join(' ')]; };
          window.__krafstiApp={readPath:async p=>{ if(!F[p]) throw new Error('no existe'); return new File([by(F[p])],p.split('/').pop()); },writePath:async(p,b)=>{ G[p]=b; },inv:async(n,a)=>{ if(!(a.ruta in F)&&!(a.ruta in G)) throw new Error('no'); return {}; },parent:p=>p.split('/').slice(0,-1).join('/'),base:p=>p.split('/').pop(),join:(a,b)=>a+'/'+b}; const o={};
          o.a=await M('convertir_archivos',{rutas:['/f/IMG_1.heic','/f/foto.jpg'],formato:'jpg',lado_max_px:320}); o.b=await M('convertir_archivos',{rutas:['/f/IMG_1.heic'],formato:'jpg'}); o.c=await M('convertir_archivos',{rutas:['/f/IMG_1.heic','/f/foto.jpg'],formato:'pdf',nombre_pdf:'album',carpeta:'/g',hoja:'carta'}); o.d=await M('convertir_archivos',{rutas:['/f/folleto.pdf','/f/nada.png'],formato:'png',paginas:[2],ppp_de_pdf_y_svg:72});
          o.e=await M('anadir_pdf',{ruta:'/f/folleto.pdf',pagina:2,como:'dibujo'}); o.t=__T.ED.layers.map(L=>L.type).join(); o.f=await M('anadir_pdf',{ruta:'/f/folleto.pdf',pagina:9}); o.g=await M('anadir_imagen',{ruta:'/f/IMG_1.heic'}); o.h=await M('guia',{buscar:'pasar fotos del iphone a jpg'}); o.i=await M('guia',{buscar:'pdf varias paginas'}); o.G=Object.keys(G); window.__krafstiApp=A0; return o; }""", FI)
        check('(1.72) el asistente convierte (sin pisar nada), junta en PDF, trae páginas de un PDF y encuentra las recetas', not any(r[k][0] for k in 'abcdeg') and r['f'][0] and '3 páginas' in r['f'][1] and r['t'] == 'path,path' and r['G'] == ['/f/IMG_1.jpg', '/f/foto_convertida.jpg', '/f/IMG_1 (2).jpg', '/g/album.pdf', '/f/folleto_pag2.png'] and 'GPS' in r['a'][1] and 'nada.png' in r['d'][1] and 'iPhone' in r['h'][1] and 'página de un PDF' in r['i'][1], r)
        await clear()

        # ---------- (1.73) Convertir dibujos: DXF, SVG, PDF vectorial ----------
        print('Dibujos'); import ezdxf as _dx, subprocess as _sp, tempfile as _tf; from ezdxf import path as _dp
        DXF = {'name': 'placa.dxf', 'mimeType': '', 'buffer': (FIX / 'placa.dxf').read_bytes()}; ADO = {'name': 'adorno.svg', 'mimeType': 'image/svg+xml', 'buffer': (FIX / 'adorno.svg').read_bytes()}
        ADL = {**ADO, 'buffer': re.sub(rb'<text.*?</text>', b'', ADO['buffer'].replace(b'url(#grad)', b'#795548'), flags=re.S)}
        def lee_dxf(b):
            f = pathlib.Path(_tf.mkdtemp()) / 'a.dxf'; f.write_bytes(b); d = _dx.readfile(f); a = d.audit(); m = d.modelspace(); bb = _dx.bbox.extents(m) if hasattr(_dx, 'bbox') else __import__('ezdxf.bbox').bbox.extents(m)
            return d, len(a.errors) + len(a.fixes), m, [round(bb.size.x, 2), round(bb.size.y, 2)]
        import ezdxf.bbox
        await clear(); await pg.click('#tabConv'); await pg.click('#cClear') if await pg.is_enabled('#cClear') else None
        await pg.set_input_files('#cFile', files=[DXF]); await pg.click('[data-cv=dxfsvg]'); await espera(); sv = (await sal()).decode(); r = await ev("()=>{ const o=__T.CV.items[0].out; return [o.name,o.W,o.H,o.med,o.extra,document.getElementById('cDxfWrap').hidden,document.getElementById('cTamSec').hidden]; }"); SHOTS and await pg.screenshot(path=str(SHOTS / 'dxf.png'))
        check('(1.73) DXF a SVG: medida, bloques, capa apagada fuera, textos avisados y contorno unido', r[0] == 'placa.svg' and abs(r[1] - 100) < 0.01 and abs(r[2] - 60) < 0.01 and sv.count('<path') == 7 and 'Un texto' in r[4] and r[5:] == [False, True] and 'width="100mm"' in sv and sv.count('Z"') == 6, [r, sv.count('<path'), sv.count('Z"')])
        await pg.select_option('#cDxfU', '25.4'); await espera(); r = await ev("()=>[__T.CV.items[0].out.W,__T.CV.items[0].out.H]"); await pg.select_option('#cDxfU', '0'); check('(1.73) unidades del DXF: en pulgadas mide 25,4 veces más', abs(r[0] - 2540) < 0.1 and abs(r[1] - 1524) < 0.1, r)
        await pg.click('[data-cv=svgdxf]'); await espera(); d, mal, m, bb = lee_dxf(await sal()); ti = sorted(e.dxftype() for e in m); placa = [e for e in m if e.dxftype() == 'LWPOLYLINE' and len(e) == 8 or e.dxftype() == 'LWPOLYLINE' and e.dxf.layer == 'Rojo']; ar = __import__('ezdxf.math').math.area(list(_dp.make_path(placa[0]).flattening(0.001)))
        check('(1.73) DXF de salida: válido fuera, en mm, círculos de verdad, arcos y capas por color', mal == 0 and d.units == 4 and ti.count('CIRCLE') == 4 and {l.dxf.name for l in d.layers} >= {'Rojo', 'Azul'} and bb == [100, 60] and abs(abs(ar) - (6000 - (4 - 3.14159265) * 100)) < 0.3 and len(placa) == 1 and len(placa[0]) <= 17, [mal, ti, bb, ar, [len(p) for p in placa]])
        await pg.click('#cClear'); await pg.set_input_files('#cFile', files=[ADL, {'name': 'ab.svg', 'mimeType': 'image/svg+xml', 'buffer': b'<svg xmlns="http://www.w3.org/2000/svg" width="50mm" height="40mm" viewBox="0 0 100 80"><rect width="100" height="80" fill="#fff"/><path d="M10 40 C10 0 90 80 90 40" fill="none" stroke="#00f"/></svg>'}]); await espera(); d, mal, m, bb = lee_dxf(await sal(1)); e = list(m)
        cur = [(p.x, p.y) for p in _dp.make_path(e[0]).flattening(0.001)]; B = lambda t: (((1-t)**3*10+3*(1-t)**2*t*10+3*(1-t)*t*t*90+t**3*90)/2, 40-((1-t)**3*40+3*(1-t)**2*t*0+3*(1-t)*t*t*80+t**3*40)/2)
        import math as _m
        def dseg(q, a, b_): L2 = (b_[0]-a[0])**2+(b_[1]-a[1])**2 or 1e-12; t = max(0, min(1, ((q[0]-a[0])*(b_[0]-a[0])+(q[1]-a[1])*(b_[1]-a[1]))/L2)); return _m.hypot(q[0]-a[0]-t*(b_[0]-a[0]), q[1]-a[1]-t*(b_[1]-a[1]))
        peor = max(min(dseg(B(i/200), cur[k], cur[k+1]) for k in range(len(cur)-1)) for i in range(201))
        check('(1.73) una curva a DXF: arcos a menos de 0,02 mm de la original, pocos puntos y sin el fondo de la hoja', mal == 0 and len(e) == 1 and peor < 0.02 and len(e[0]) < 60 and e[0].closed is False, [mal, len(e), peor, len(e[0])])
        await pg.click('[data-cv=unpdf]'); await pg.uncheck('#cUno'); await pg.select_option('#cHoja', 'carta'); await espera(); pdc = _pk.open(_io2.BytesIO(await sal())); crt = pdc.pages[0]; crt = [float(crt.MediaBox[2]), crt.Contents.read_bytes()[:12]]; await pg.select_option('#cHoja', 'foto'); await espera(); pd = _pk.open(_io2.BytesIO(await sal())); q = pd.pages[0]; mb = [round(float(v), 1) for v in q.MediaBox]; con = q.Contents.read_bytes(); f = pathlib.Path(_tf.mkdtemp()); (f / 'a.pdf').write_bytes(await sal()); _sp.run(['pdftoppm', '-r', '96', '-png', '-singlefile', str(f / 'a.pdf'), str(f / 'a')], check=True); im = _Im.open(f / 'a.png').convert('RGB')
        SHOTS and im.save(SHOTS / 'pdfvec.png'); r = await ev("()=>__T.CV.items.map(i=>[i.err,i.out&&i.out.med,i.out&&i.out.extra])")
        check('(1.73) SVG a PDF: vectorial, a su medida (también en hoja Carta) y con sus colores', len(mb) == 4 and b' c ' in con and '/XObject' not in q.Resources and im.getpixel((im.width // 2, im.height // 2))[1] > 100 and abs(mb[2] - 60 / 25.4 * 72) < 1.5 and crt == [612, b'q 1 0 0 1 22'], [crt, mb, im.size, im.getpixel((im.width // 2, im.height // 2)), r])
        await pg.check('#cUno'); await pg.click('#cClear'); await pg.set_input_files('#cFile', files=[{'name': 't.svg', 'mimeType': 'image/svg+xml', 'buffer': b'<svg xmlns="http://www.w3.org/2000/svg" width="50mm" height="25mm" viewBox="0 0 100 50"><rect width="50" height="50" fill="#0a0"/><text x="5" y="30">Hola</text></svg>'}, ADL]); await espera(); r = await ev("()=>__T.CV.items.map(i=>[i.err,!!(i.out&&i.out.vec),i.out&&i.out.extra])"); pd = _pk.open(_io2.BytesIO(_b64.b64decode(await ev("async()=>await (" + B64 + ")(await __T.cvPdfTodo())"))))
        check('(1.73) PDF con textos: va como imagen y lo dice; se junta con las páginas vectoriales', r[0][0] == '' and not r[0][1] and 'como imagen' in r[0][2] and r[1][1] and len(pd.pages) == 2 and '/XObject' in pd.pages[0].Resources and '/XObject' not in pd.pages[1].Resources, r)
        await pg.click('#cClear'); await pg.set_input_files('#cFile', files=[{'name': 'folleto.ai', 'mimeType': 'application/postscript', 'buffer': (FIX / 'adorno.pdf').read_bytes()}, GPS, {'name': 'roto.dxf', 'mimeType': '', 'buffer': b'hola\nque tal'}]); await pg.wait_for_timeout(1500)
        if await pg.evaluate("()=>document.getElementById('pdfDlg').open"): await pg.click('#pdfOk')
        await pg.click('label[for=cf-svg]'); await pg.wait_for_function("()=>__T.CV.items.length===3"); await espera(); r = await ev("()=>__T.CV.items.map(i=>[i.file.name,i.err,i.out&&i.out.name,i.out&&i.out.med])"); r.sort(); check('(1.73) Illustrator a SVG; una foto manda a Vectorizar; un DXF roto avisa sin parar', r[0][1] == '' and r[0][2].endswith('.svg') and 'Vectorizar' in r[1][1] and 'no parece un DXF' in r[2][1], r)
        await pg.click('label[for=cf-jpg]'); await pg.click('#cClear'); await pg.click('#tabEd'); await clear(); await ev("()=>__T.edPane('add')"); await pg.set_input_files('#edVecFile', files=[DXF]); await pg.wait_for_function("()=>__T.ED.layers.length>4", timeout=20000); r = await ev("()=>{ const k=25.4/__T.ED.ppi, B=__T.ED.layers.filter(L=>L.type==='path').map(L=>{ const b=__T.edPBox(L.p); return [Math.round((b.x1-b.x0)*k*L.s*10)/10,Math.round((b.y1-b.y0)*k*L.s*10)/10]; }); return [B,document.getElementById('edToast').textContent]; }"); SHOTS and await pg.screenshot(path=str(SHOTS / 'dxfcomp.png'))
        check('(1.73) Componer abre un DXF a su medida y como contornos', [100, 60] in r[0] and [6, 6] in r[0] and len(r[0]) == 7, r)
        d, mal, m, bb = lee_dxf((await ev("async()=>(await __T.edBuildDxf()).dxf")).encode()); check('(1.73) Componer exporta DXF: válido y con la misma medida que entró', mal == 0 and abs(bb[0] - 100) < 0.05 and abs(bb[1] - 60) < 0.05 and len(m) == 7, [mal, bb, len(m)])
        await clear(); FI = {k: _b64.b64encode((FIX / n).read_bytes()).decode() for k, n in {'/f/placa.dxf': 'placa.dxf', '/f/adorno.svg': 'adorno.svg', '/f/foto.jpg': 'con_gps.jpg'}.items()}
        r = await pg.evaluate("""async F=>{ const A0=window.__krafstiApp, G={}, by=s=>{ const b=atob(s),u=new Uint8Array(b.length); for(let i=0;i<b.length;i++) u[i]=b.charCodeAt(i); return u; }, M=async(n,a)=>{ const q=await window.__krafstiMCP.llamar(n,a); return [!!q.isError,q.content.map(c=>c.text||'').join(' ')]; };
          window.__krafstiApp={readPath:async p=>{ if(!F[p]) throw new Error('no existe'); return new File([by(F[p])],p.split('/').pop()); },writePath:async(p,b)=>{ G[p]=b; },inv:async(n,a)=>{ if(!(a.ruta in F)&&!(a.ruta in G)) throw new Error('no'); return {}; },parent:p=>p.split('/').slice(0,-1).join('/'),base:p=>p.split('/').pop(),join:(a,b)=>a+'/'+b}; const o={};
          o.a=await M('convertir_archivos',{rutas:['/f/placa.dxf','/f/foto.jpg'],formato:'svg'}); o.b=await M('convertir_archivos',{rutas:['/f/adorno.svg'],formato:'dxf'}); o.c=await M('anadir_dibujo',{ruta:'/f/placa.dxf'}); o.n=__T.ED.layers.length; o.d=await M('exportar',{formato:'dxf',ruta:'/g/pieza'}); o.e=await M('anadir_dibujo',{ruta:'/f/foto.jpg'}); o.h=await M('guia',{buscar:'pasar dxf a svg'}); o.i=await M('guia',{buscar:'abrir plano de autocad'}); o.G=Object.keys(G); window.__krafstiApp=A0; return o; }""", FI)
        check('(1.73) el asistente convierte, trae y exporta DXF, y encuentra las recetas', not any(r[k][0] for k in 'abcd') and r['e'][0] and r['n'] >= 7 and r['G'] == ['/f/placa.svg', '/f/adorno.dxf', '/g/pieza.dxf'] and 'Vectorizar' in r['a'][1] and 'Un texto' in r['a'][1] and 'Illustrator a SVG' in r['h'][1] and 'plano DXF' in r['i'][1], r)
        await clear()

        # ---------- (1.75) PSD de Photoshop ----------
        print('PSD'); import numpy as _np; from psd_tools import PSDImage as _PS
        PSDF = lambda n: {'name': n, 'mimeType': 'image/vnd.adobe.photoshop', 'buffer': (FIX / n).read_bytes()}
        capas = "()=>__T.ED.layers.map(L=>[L.type,L.name||L.bname,L.op,L.vis,L.foldName||'',L.blend||''])"
        await pg.click('#tabEd'); await clear(); await ev("()=>__T.edPane('add')"); await pg.set_input_files('#edFile', files=[PSDF('formas.psd')]); await pg.wait_for_function("()=>__T.ED.layers.length>=9", timeout=20000); r = await ev(capas); t = await toast(); W = await ev("()=>[__T.ED.W,__T.ED.H]")
        check('(1.75) abre un PSD: nombres, formas editables, degradado y el lienzo a su tamaño', W == [32, 32] and [x[1] for x in r][:4] == ['Gradient Fill 1', 'Rectangle 1', 'Rounded Rectangle 1', 'Ellipse 1'] and all(x[0] == 'path' for x in r[1:6]) and any(x[0] == 'img' for x in r) and '10 capas' in t, [W, r, t])
        await pg.set_input_files('#edFile', files=[PSDF('mesas.psd')]); await pg.wait_for_function("()=>__T.ED.layers.length>=13", timeout=20000); r = await ev(capas); t = await toast(); check('(1.75) con algo ya en el lienzo, el PSD entra encima, reducido, y los grupos como carpetas', len(r) == 14 and [x[4] for x in r[-4:]] == ['Artboard 1'] * 2 + ['Artboard 2'] * 2 and 'Reducido' in t and await ev("()=>__T.ED.W") == 32, [r[-4:], t])
        await ev("()=>document.getElementById('hUndo').click()"); check('(1.75) y se deshace de una vez', await ev("()=>__T.ED.layers.length") == 10)
        # exportar: capas, carpeta, fusión, opacidad, oculta, máscara, sombra y texto
        await clear(); await ev("""async()=>{ const T=__T, E=T.ED; E.W=600; E.H=400; E.ppi=300; T.edSyncCanvasUI(); T.edAddShape('rect'); let L=T.edSelL(); Object.assign(L,{x:200,y:200,op:50,lname:'Caja «ñ» 日本'}); T.edAddShape('ellipse'); L=T.edSelL(); Object.assign(L,{x:350,y:200,blend:'multiply',fold:'f1',foldName:'Grupo ñ',so:{ang:120,dist:10,blur:8,op:60,col:'#000000'}}); T.edAddText(); L=T.edSelL(); Object.assign(L,{x:300,y:120,rot:20,fold:'f1',foldName:'Grupo ñ'}); T.edAddShape('star'); L=T.edSelL(); L.vis=false; T.edSelChanged(); await document.fonts.ready; }""")
        d = _b64.b64decode(await ev("async()=>{ const P=await __T.edBuildPsd(); return await (" + B64 + ")(P.blob); }")); png = _b64.b64decode(await ev("async()=>await (" + B64 + ")(await __T.edBlob('png'))")); ps = _PS.open(_io2.BytesIO(d)); ds = [(l.name, l.kind, l.opacity, l.visible, str(l.blend_mode).split('.')[-1]) for l in ps.descendants()]
        def sobre(im): im = im.convert('RGBA'); b = _Im.new('RGBA', im.size, 'white'); b.alpha_composite(im); return _np.asarray(b.convert('RGB')).astype(int)
        rec = sobre(ps.composite(force=True)); orig = sobre(_Im.open(_io2.BytesIO(png))); fin = _np.asarray(ps.topil().convert('RGBA') if ps.topil().mode == 'RGBA' else ps.topil().convert('RGB')); fin = sobre(ps.topil())
        SHOTS and _Im.fromarray(_np.hstack([orig, rec, fin]).astype('uint8')).save(SHOTS / 'psd.png')
        check('(1.75) PSD exportado, leído con otro programa: capas, carpeta, opacidad, fusión, oculta y nombres con ñ', [x[0] for x in ds][0] == 'Caja ñ 日本' and ds[0][2] in (127, 128) and ds[1][1] == 'group' and ds[1][0] == 'Grupo ñ' and ds[2][0] == 'Sombra de Círculo' and ds[3][4] == 'MULTIPLY' and ds[-1][3] is False and len(ds) == 6 and ps.size == (600, 400) and round(ps.image_resources.get_data(1005).horizontal / 65536 if ps.image_resources.get_data(1005).horizontal > 5000 else ps.image_resources.get_data(1005).horizontal) == 300, ds)
        check('(1.75) y se ve igual: por capas y en la imagen final', abs(rec - orig).mean() < 0.6 and abs(fin - orig).mean() < 0.3, [abs(rec - orig).mean(), abs(fin - orig).mean()])
        await ev("async()=>{ const P=await __T.edBuildPsd(); window.__p0=__T.edRender(false); await __T.psdColoca(await P.blob.arrayBuffer(),'vuelta',true); }"); r = await ev("""()=>{ const a=window.__p0, b=__T.edRender(false), d=c=>c.getContext('2d').getImageData(0,0,600,400).data, A=d(a), B=d(b); let s=0; for(let i=0;i<A.length;i++) s+=Math.abs(A[i]-B[i]); return [s/A.length,__T.ED.layers.map(L=>[L.name,L.op,L.vis,L.foldName||'',L.blend||'']),__T.ED.ppi]; }"""); check('(1.75) ida y vuelta: el PSD guardado se abre igual', r[0] < 0.6 and r[1][0][:2] == ['Caja ñ 日本', 50] and r[1][1][3:] == ['Grupo ñ', 'multiply'] and r[1][4][2] is False and r[2] == 300, r)
        # máscara de Krafsti
        await clear(); await ev("()=>{ const T=__T; T.ED.W=300; T.ED.H=300; T.edAddShape('rect'); Object.assign(T.edSelL(),{x:150,y:150}); T.edAddShape('ellipse'); Object.assign(T.edSelL(),{x:150,y:150,clip:'all',s:0.5}); T.edSelChanged(); }"); d = _b64.b64decode(await ev("async()=>await (" + B64 + ")((await __T.edBuildPsd()).blob)")); png = _b64.b64decode(await ev("async()=>await (" + B64 + ")(await __T.edBlob('png'))")); ps = _PS.open(_io2.BytesIO(d)); check('(1.75) las máscaras van ya aplicadas', len(list(ps)) == 1 and abs(sobre(ps.composite(force=True)) - sobre(_Im.open(_io2.BytesIO(png)))).mean() < 0.5, [l.name for l in ps])
        # Convertir, Vectorizar, dañado, asistente
        await clear(); await pg.click('#tabConv'); (await pg.is_enabled('#cClear')) and await pg.click('#cClear'); await pg.click('label[for=cf-png]'); await pg.set_input_files('#cFile', files=[PSDF('mesas.psd'), {'name': 'roto.psd', 'mimeType': '', 'buffer': (FIX / 'mesas.psd').read_bytes()[:3000]}]); await espera(); i = _Im.open(_io2.BytesIO(await sal())); r = await ev("()=>__T.CV.items.map(i=>[i.err,i.out&&i.out.name])"); check('(1.75) PSD a PNG en Convertir; uno roto avisa', i.size == (750, 550) and i.convert('RGB').getpixel((20, 20))[2] > 150 and r[0] == ['', 'mesas.png'] and 'PSD' in r[1][0], [i.size, r]); await pg.click('#cClear'); await pg.click('label[for=cf-jpg]')
        await pg.click('#tabEd'); await clear(); FI = {'/f/mesas.psd': _b64.b64encode((FIX / 'mesas.psd').read_bytes()).decode()}
        r = await pg.evaluate("""async F=>{ const A0=window.__krafstiApp, G={}, by=s=>{ const b=atob(s),u=new Uint8Array(b.length); for(let i=0;i<b.length;i++) u[i]=b.charCodeAt(i); return u; }, M=async(n,a)=>{ const q=await window.__krafstiMCP.llamar(n,a); return [!!q.isError,q.content.map(c=>c.text||'').join(' ')]; };
          window.__krafstiApp={readPath:async p=>new File([by(F[p])],p.split('/').pop()),writePath:async(p,b)=>{ G[p]=b; },inv:async()=>({}),parent:p=>p.split('/').slice(0,-1).join('/'),base:p=>p.split('/').pop(),join:(a,b)=>a+'/'+b}; const o={};
          o.a=await M('anadir_imagen',{ruta:'/f/mesas.psd'}); o.b=await M('exportar',{formato:'psd',ruta:'/g/sale'}); o.h=await M('guia',{buscar:'abrir archivo de photoshop'}); o.G=Object.keys(G); window.__krafstiApp=A0; return o; }""", FI)
        check('(1.75) el asistente trae y saca PSD, y encuentra la receta', not r['a'][0] and 'Ids' in r['a'][1] and not r['b'][0] and '4 capas' in r['b'][1] and r['G'] == ['/g/sale.psd'] and 'PSD de Photoshop' in r['h'][1], r); await clear()

        # ---------- (1.76) pegatina con contorno suave, su corte, y Retocar para los asistentes ----------
        print('Pegatinas'); ZO = {'name': 'zorro.png', 'mimeType': 'image/png', 'buffer': (FIX / 'recorte_con_dientes.png').read_bytes()}; ZB = _b64.b64encode(ZO['buffer']).decode()
        r = await ev("""async b=>{ const im=await __T.loadImg('data:image/png;base64,'+b), c=document.createElement('canvas'); c.width=im.width; c.height=im.height; const g=c.getContext('2d'); g.drawImage(im,0,0); const d=g.getImageData(0,0,c.width,c.height).data, o={}, mide=(r,ok)=>{ const m=new Uint8Array(r.W*r.H); for(let j=0;j<m.length;j++) m[j]=ok(r.d,j*4)?1:0; let p=0,a=0; const R=__T.bqTrace(m,r.W,r.H,0.5); R.forEach(q=>q.forEach((A,i)=>{ const B=q[(i+1)%q.length], C=q[(i+2)%q.length]; const u=Math.atan2(B[1]-A[1],B[0]-A[0]), v=Math.atan2(C[1]-B[1],C[0]-B[0]); let t=Math.abs(v-u); if(t>Math.PI) t=2*Math.PI-t; a+=t; })); return a/2/Math.PI; };
          for(const s of [0,5,10]){ const r=__T.stkMake(d,c.width,c.height,{n:6,line:4,border:5,suave:s,lineCol:'#1c1a17'}); o[s]=[+mide(r,(d,k)=>d[k+3]>127).toFixed(1),r.W-c.width,r.H-c.height]; } return o; }""", ZB)
        check('(1.76) contorno más suave: el borde blanco da menos vueltas cuanto más sube, y la imagen crece igual por los cuatro lados', r['0'][0] > r['5'][0] * 1.5 and r['5'][0] >= r['10'][0] and r['10'][0] < 4 and all(x[1] == x[2] and x[1] % 2 == 0 for x in r.values()), r)
        await clear(); await pg.click('#tabBg'); await pg.set_input_files('#bgFile', files=[ZO]); await pg.wait_for_timeout(700); await ev("()=>{ window.__T.BG.edLink=null; __T.bgSyncLink(); window.bgPane('img'); document.getElementById('bgToast').textContent=''; }"); v0 = await pg.is_visible('#bgStkEd'); await pg.click('#bgStk'); await pg.wait_for_function("/Estilo pegatina/.test(document.getElementById('bgToast').textContent)", timeout=60000); await pg.locator('#bgStkEd').scroll_into_view_if_needed(); SHOTS and await pg.screenshot(path=str(SHOTS / 'peg_retocar.png')); await pg.click('#bgStkEd'); await pg.wait_for_function("()=>__T.ED.layers.length===2 && /corte/.test(document.getElementById('edToast').textContent)", timeout=20000)
        corte = """()=>{ const E=__T.ED.layers, N=E.find(L=>L.cut), I=E.find(L=>L.type==='img'), b=__T.edPBox(N.p), q=__T.edInkBox(I), k=25.4/__T.ED.ppi; return {orden:E.map(L=>L.type), cut:!!N.cut, anillos:1+(N.p.more||[]).length, puntos:N.p.pts.length, dentro:[(N.x+b.x0*N.s-q.x0)*k,(q.x1-N.x-b.x1*N.s)*k,(N.y+b.y0*N.s-q.y0)*k,(q.y1-N.y-b.y1*N.s)*k], sel:__T.edSelSet().length}; }"""
        r = await ev(corte); t = await toast(); SHOTS and await pg.screenshot(path=str(SHOTS / 'peg_componer.png')); check('(1.76) «Llevar a Componer con su corte»: la línea ✂ va por dentro del borde blanco, a 0,3 mm, y quedan elegidas las dos', v0 is False and r['orden'] == ['path', 'img'] and r['cut'] and r['anillos'] == 1 and r['puntos'] < 700 and all(0.15 < x < 0.5 for x in r['dentro']) and r['sel'] == 2 and 'mm' in t, [v0, r, t])
        await clear(); PM = """async ([F,L])=>{ const A0=window.__krafstiApp, by=s=>{ const b=atob(s),u=new Uint8Array(b.length); for(let i=0;i<b.length;i++) u[i]=b.charCodeAt(i); return u; }; window.__krafstiApp={readPath:async p=>new File([by(F[p])],p.split('/').pop(),{type:'image/png'}),base:p=>p.split('/').pop()}; const o=[];
          for(const [n,a] of L){ if(a.id==='ult') a.id=__T.ED.layers.filter(L=>L.type==='img').pop().id; const q=await window.__krafstiMCP.llamar(n,a), I=__T.ED.layers.filter(L=>L.type==='img').pop(), b=I&&__T.edInkBox(I), S=I&&__T.EDSRC.get(I.src); o.push([!!q.isError,q.content.map(c=>c.text||'').join(' '),b&&[b.x0,b.y0,b.x1,b.y1].map(Math.round),S&&[S.width,S.height],__T.ED.layers.length]); } window.__krafstiApp=A0; return o; }"""
        r = await pg.evaluate(PM, [{'/f/z.png': ZB}, [['nuevo_diseno', {'ancho_mm': 120, 'alto_mm': 120, 'descartar_cambios': True}], ['anadir_imagen', {'ruta': '/f/z.png', 'ancho_mm': 60}], ['estilo_pegatina', {'id': 'ult', 'colores': 5, 'suavidad': 7}], ['deshacer', {}], ['estilo_pegatina', {'id': 'ult', 'linea_de_corte': False, 'borde_blanco': 0}], ['estilo_pegatina', {'id': 'ult', 'colores': 99}], ['guia', {'buscar': 'hacer una pegatina y cortarla'}]]])
        c0, c1 = r[1][2], r[2][2]; cen = lambda b: [(b[0] + b[2]) / 2, (b[1] + b[3]) / 2]
        check('(1.76) el asistente hace la pegatina con su corte, sin moverla ni cambiar su escala; se deshace de una vez', not r[2][0] and 'Línea de corte' in r[2][1] and 'OJO' not in r[2][1] and r[2][4] == 2 and max(abs(a - b) for a, b in zip(cen(c0), cen(c1))) <= 4 and c1[0] < c0[0] and r[3][2] == c0 and r[3][4] == 1 and not r[4][0] and r[4][4] == 1 and r[5][0] and 'Estilo pegatina' in r[6][1], r)
        if not SIN_IA:
            peq = _Im.open(FIX / 'recorte_con_dientes.png').convert('RGBA'); f = _Im.new('RGB', peq.size, '#9db7c9'); f.paste(peq, (0, 0), peq); f = f.resize((235, 255)); bf = _io2.BytesIO(); f.save(bf, 'PNG')
            r = await pg.evaluate(PM, [{'/f/p.png': _b64.b64encode(bf.getvalue()).decode()}, [['nuevo_diseno', {'ancho_mm': 120, 'alto_mm': 120, 'descartar_cambios': True}], ['anadir_imagen', {'ruta': '/f/p.png', 'ancho_mm': 60}], ['estilo_pegatina', {'id': 'ult'}], ['deshacer', {}], ['ampliar_imagen', {'id': 'ult', 'veces': 4}], ['quitar_fondo', {'id': 'ult'}], ['estilo_pegatina', {'id': 'ult', 'lineas_de_dentro': 'ia_finas'}], ['deshacer', {}], ['pasar_a_lineas', {'id': 'ult', 'intensidad': 70}]]]); SHOTS and await pg.screenshot(path=str(SHOTS / 'peg_lineas.png'))
            check('(1.76) el asistente, con la IA: avisa si no se quitó el fondo; amplía ×4 sin cambiar de tamaño ni de sitio; pegatina con líneas de la IA; y pasa a líneas', not any(x[0] for x in r) and 'OJO' in r[2][1] and r[4][3] == [940, 1020] and max(abs(a - b) for a, b in zip(r[4][2], r[1][2])) <= 3 and 'OJO' not in r[6][1] and r[6][4] == 2 and 'pasada a líneas' in r[8][1], [[x[0], x[1][:200], *x[2:]] for x in r])
        await clear()

        # ---------- (1.71) PDF con varias páginas, fotos y textos ----------
        print('PDF')
        await pg.click('#tabEd'); await clear(); await pg.click('#edPTabs [data-pane=add]')
        PDF3 = {'name': 'folleto.pdf', 'mimeType': 'application/pdf', 'buffer': (FIX / 'tres_paginas.pdf').read_bytes()}
        await pg.set_input_files('#edVecFile', files=[PDF3]); await pg.wait_for_selector('#pdfDlg[open]'); await pg.wait_for_timeout(1500)
        r = await ev("()=>({n:document.querySelectorAll('#pdfPags button').length,mini:document.querySelectorAll('#pdfPags canvas').length,img:document.getElementById('pdf-img').checked,ok:document.getElementById('pdfOk').textContent,capas:__T.ED.layers.length})")
        check('(1.71) un PDF de 3 páginas abre la ventana con las páginas en pequeño', r == {'n': 3, 'mini': 3, 'img': True, 'ok': 'Traer la página 1', 'capas': 0}, r)
        await pg.click('#pdfOk'); await pg.wait_for_timeout(1200)
        r = await ev("()=>{ const T=__T,L=T.ED.layers[0],C=T.EDSRC.get(L.src),d=C.getContext('2d').getImageData(Math.round(C.width/2),Math.round(C.height*0.3),1,1).data; return {n:T.ED.layers.length,t:L.type,nm:L.name,col:[...d],prop:C.width/C.height}; }")
        check('(1.71) la página con foto entra como imagen, con la foto', r['n'] == 1 and r['t'] == 'img' and 'pág. 1' in r['nm'] and r['col'][2] > 150 and r['col'][0] < 100 and abs(r['prop'] - 0.75) < 0.01, r)
        r = await ev("()=>{ const C=__T.EDSRC.get(__T.ED.layers[0].src),d=C.getContext('2d').getImageData(0,0,C.width,Math.round(C.height*0.13)).data; let n=0; for(let i=0;i<d.length;i+=4) if(d[i]<90) n++; return n; }"); check('(1.71) y con sus textos, aunque el PDF no lleve la letra dentro', r > 200, r)
        await clear(); await pg.set_input_files('#edVecFile', files=[PDF3]); await pg.wait_for_selector('#pdfDlg[open]'); await pg.click('#pdfPags [data-n="2"]'); await pg.check('#pdf-vec'); await pg.click('#pdfOk'); await pg.wait_for_timeout(1200)
        r = await ev("()=>({t:__T.ED.layers.map(L=>L.type),dlg:document.getElementById('pdfDlg').open,msg:document.getElementById('edToast').textContent})")
        check('(1.71) otra página, como dibujo editable', r['t'] == ['path', 'path'] and not r['dlg'] and 'página 2' in r['msg'], r)
        await clear(); await pg.set_input_files('#edVecFile', files=[PDF3]); await pg.wait_for_selector('#pdfDlg[open]'); await pg.check('#pdfMulti'); await pg.click('#pdfPags [data-n="3"]'); await pg.check('#pdf-vec'); await pg.click('#pdfOk'); await pg.wait_for_timeout(1500)
        r = await ev("()=>({c:__T.ED.layers.map(L=>[L.type,L.name||L.bname]),msg:document.getElementById('edToast').textContent})")
        check('(1.71) varias a la vez; una página con foto pedida como dibujo no rompe nada', len(r['c']) >= 2 and 'pág. 3' in r['c'][0][1] and 'pág. 1' in r['c'][-1][1] and "null" not in r['msg'], r)
        await clear(); await pg.set_input_files('#edVecFile', files=[PDF3]); await pg.wait_for_selector('#pdfDlg[open]'); await pg.click('#pdfNo'); await pg.wait_for_timeout(300)
        r = await ev("()=>[__T.ED.layers.length,document.getElementById('edToast').textContent]"); check('(1.71) cancelar no trae nada', r == [0, 'No se trajo nada del PDF.'], r)
        await clear()

        # ---------- (1.71) orden de Añadir, calco en la lista y Personalizar ----------
        print('Personalizar')
        await pg.click('#tabEd'); await clear(); await pg.click('#edPTabs [data-pane=add]')
        r = await ev("()=>['edDrop','edPaste','edImpVec','edAddText','edTplBtn','edPatBtn','edScanBtn'].map(i=>document.getElementById(i).getBoundingClientRect().top).concat([document.querySelector('[data-shape=rect]').getBoundingClientRect().top])")
        check('(1.71) Añadir: imagen, pegar, importar, formas, texto, plantillas, patrones y piezas, en ese orden', r[0] < r[1] < r[2] < r[7] < r[3] < r[4] < r[5] < r[6], r)
        r = await ev("""async()=>{ const T=__T, c=document.createElement('canvas'); c.width=c.height=300; c.getContext('2d').fillRect(0,0,300,300); const N=T.edAddImgLayer(c,'foto',400,400,0); N.op=80; N.lock=true; T.ED.sel=null; T.edSelChanged(); T.edDraw(); const b=()=>document.querySelector('.edl2 .calcobtn'), o=[];
          const L=()=>T.ED.layers[0], e=()=>[L().op,L().calco===undefined?null:L().calco,b().getAttribute('aria-pressed')]; b().click(); o.push(e()); const j=JSON.parse(T.edProjectJSON()).doc.L[0]; o.push([j.op,j.calco]); T.edUndo(); o.push(e()); T.edRedo(); o.push(e()); T.edSelect(L()); o.push(document.getElementById('ksCalcoChk').checked); b().click(); o.push(e()); return o; }""")
        check('(1.71) calco junto al ojo: al 50 % también con candado; se guarda, se deshace y vuelve a su opacidad', r == [[50, 80, 'true'], [50, 80], [80, None, 'false'], [50, 80, 'true'], True, [80, None, 'false']], r)
        r = await ev("""()=>{ const o={}, cs=()=>getComputedStyle(document.documentElement).getPropertyValue('--panel').trim(); document.getElementById('hPers').click(); for(const t of ['light','mid','dark','auto']){ document.querySelector(`[data-tema=${t}]`).click(); o[t]=[cs(),localStorage.getItem('krafsti-tema')]; } return o; }""")
        check('(1.71) Personalizar: claro, intermedio, oscuro y como el sistema, y se recuerda', r['light'] == ['#f8f6f1', 'light'] and r['mid'] == ['#47443e', 'mid'] and r['dark'] == ['#24221e', 'dark'] and r['auto'][1] is None, r)
        LEE = """async()=>{ const T=__T, by=async b=>new TextDecoder().decode(b instanceof Blob?await b.arrayBuffer():typeof b==='string'?new TextEncoder().encode(b):b), F='Ñandú & <Cía>', o={};
          const svg=await T.firmar('a.svg',(await T.edBuildSvg()).svg), png=await T.firmar('a.png',await T.edBlob('png')), jpg=await T.firmar('a.jpg',await T.edBlob('jpg')); const im=async b=>{ const i=await createImageBitmap(b); return i.width; };
          o.svg=svg; const X=new DOMParser().parseFromString(svg,'image/svg+xml'); o.svgOk=!X.querySelector('parsererror'); o.li=[...X.getElementsByTagName('rdf:li')].map(x=>x.textContent); o.w=[await im(png),await im(jpg)]; o.b64=[]; for(const b of [png,jpg]){ const u=new Uint8Array(await b.arrayBuffer()); let s=''; for(let i=0;i<u.length;i+=8000) s+=String.fromCharCode(...u.subarray(i,i+8000)); o.b64.push(btoa(s)); }
          o.proy=JSON.parse(T.edProjectJSON()).firma||null; o.tmf=T.tmfModel([{name:'a',col:'#ff0000',tris:[[[0,0,0],[1,0,0],[0,1,0]]]}],'t',{}); o.tmf=(o.tmf.x||o.tmf.xml||(Array.isArray(o.tmf)?o.tmf[0]:o.tmf.model)||o.tmf)+''; o.pdf=await by(await T.edPdfCmyk({W:1,H:1,cmyk:new Uint8Array(4),icc:new Uint8Array(4),wPt:10,hPt:10,title:'t',cond:'c',info:'i'})); return o; }"""
        r0 = await ev(LEE)
        await pg.fill('#firAutor', 'Ñandú & <Cía>'); await pg.fill('#firMarca', 'Marca'); await pg.fill('#firWeb', 'ejemplo.com'); await pg.fill('#firCopy', '© 2026 Ñandú'); await pg.click('#persClose')
        r = await ev(LEE); import base64 as _b, io as _io
        from PIL import Image as _I
        ip = _I.open(_io.BytesIO(_b.b64decode(r['b64'][0]))); ip.load(); ij = _I.open(_io.BytesIO(_b.b64decode(r['b64'][1]))); ij.load(); W0 = [await ev('()=>__T.ED.W')] * 2
        hexa = '\u00d1and\u00fa & <C\u00eda> \u00b7 Marca'.encode('utf-16-be').hex().upper()
        check('(1.71) firma: vacía no deja rastro; puesta, va en SVG, PNG, JPG, PDF, 3MF y proyecto, y los archivos se abren bien',
              not any(k in r0['svg'] + r0['tmf'] + r0['pdf'] for k in ('<metadata><rdf', 'Designer', '/Author')) and r0['proy'] is None and r['svgOk'] and r['li'] == ['Ñandú & <Cía>', 'Marca', '© 2026 Ñandú'] and r['w'] == W0
              and ip.text.get('Author') == 'Ñandú & <Cía> · Marca' and ip.text.get('Copyright') == '© 2026 Ñandú' and ip.info.get('dpi') and '© 2026 Ñandú'.encode() in _b.b64decode(r['b64'][1]) and ij.info.get('jfif_density', (0,))[0] > 72
              and r['proy']['marca'] == 'Marca' and 'Designer">Ñandú &amp; &lt;C' in r['tmf'] and hexa in r['pdf'], [r['li'], r['w'], W0, ip.text.get('Author'), ip.info.get('dpi'), ij.info.get('jfif_density'), r['proy'], r['tmf'][:400], hexa in r['pdf']])
        await ev("()=>{ localStorage.removeItem('krafsti-firma'); localStorage.removeItem('krafsti-tema'); }"); await clear()

        # ---------- (1.70) patrones y rompecabezas ----------
        print('Patrones')
        await pg.click('#tabEd'); await clear()
        r = await ev("""async()=>{ const T=__T, mm=x=>x*25.4/T.ED.ppi, r=await T.ptInsert({...T.PT_DEF,tipo:'rejilla',mot:'circulo',tam:10,filas:3,cols:4,sx:5,sy:2}), L=r.L, b=T.edInkBox(L);
          return {n:1+L.p.more.length, w:mm(b.x1-b.x0), h:mm(b.y1-b.y0), puntos:L.p.pts.length, pat:L.pat.rol, capas:T.ED.layers.length}; }""")
        check('(1.70) rejilla: 3 × 4 círculos de 10 mm con su separación, a la medida exacta y con curvas', r['n'] == 12 and abs(r['w'] - 55) < 0.4 and abs(r['h'] - 34) < 0.4 and r['puntos'] == 4 and r['pat'] == 'patron', r)
        await clear()
        r = await ev("""async()=>{ const T=__T, L={id:++T.ED.seq,type:'shape',x:1000,y:1000,s:1,rot:0,fh:false,fv:false,op:100,vis:true,lock:false,sh:{kind:'ellipse',w:1200,h:1200,rad:0,sides:6,inner:45,fill:T.tplFill('#2f7d4f'),sw:0,sc:'#000000'}}; T.ED.layers.push(L);
          const r=await T.ptInsert({...T.PT_DEF,tipo:'rejilla',mot:'hexagono',tam:8,sx:2,sy:2,tres:true,donde:'capa:'+L.id,res:'agujeros',marg:3}), N=r.L, u=T.ED.ppi/25.4;
          const lejos=Math.max(...N.p.more.flat().map(q=>Math.hypot(q.x,q.y)))/u, c=N.p.more.map(x=>{ const X=x.map(q=>q.x),Y=x.map(q=>q.y); return [(Math.min(...X)+Math.max(...X))/2,(Math.min(...Y)+Math.max(...Y))/2]; });
          let d=1e9; for(let i=0;i<c.length;i++) for(let j=0;j<i;j++) d=Math.min(d,Math.hypot(c[i][0]-c[j][0],c[i][1]-c[j][1])/u);
          const svg=(await T.edPairBuild()).svg; T.edUndo(); const v=T.ED.layers[0].type; T.edRedo(); return {id:N.id===L.id, capas:T.ED.layers.length, n:N.p.more.length, corte:N.cut, lejos, d, contornos:(svg.match(/M/g)||[]).length-0, v, R:600/u}; }""")
        check('(1.70) malla: los hexágonos agujerean el círculo, enteros y a 3 mm del borde, con 2 mm de pared; se deshace', r['id'] and r['capas'] == 1 and r['n'] > 30 and r['corte'] and r['lejos'] <= r['R'] - 2.95 and abs(r['d'] - 10) < 0.05 and r['contornos'] == r['n'] + 1 and r['v'] == 'shape', r)
        await ev("()=>{ const T=__T; T.edSelect(T.ED.layers[0]); T.edPane('layer'); }"); await pg.click('#edPatEdit'); await pg.wait_for_timeout(300); n0 = r['n']
        await pg.fill('#pt_tam', '16'); await pg.wait_for_timeout(400); await pg.click('#ptMake'); await pg.wait_for_timeout(500)
        r = await T("()=>({n:__T.ED.layers[0].p.more.length, capas:__T.ED.layers.length, abierta:document.getElementById('ptDlg').open, tam:__T.ED.layers[0].pat.v.tam})")
        check('(1.70) «Cambiar el patrón» rehace la malla desde la forma entera', r['capas'] == 1 and 0 < r['n'] < n0 and not r['abierta'] and r['tam'] == 16, [n0, r])
        await clear()
        r = await ev("""async()=>{ const T=__T, r=await T.ptInsert({...T.PT_DEF,tipo:'circulo',mot:'corazon',tam:10,copias:5,radio:30}), L=r.L, a=[L.x,L.y]; L.x+=100; await T.edSelChanged(); T.ptOpen(L); await new Promise(r=>setTimeout(r,200)); document.getElementById('ptMake').click(); await new Promise(r=>setTimeout(r,400));
          const N=T.ED.layers[0]; return {n:1+N.p.more.length, dx:N.x-a[0], dy:N.y-a[1], capas:T.ED.layers.length}; }""")
        check('(1.70) círculo: 5 copias; al rehacerlo se queda donde se había movido', r['n'] == 5 and abs(r['dx'] - 100) < 0.1 and abs(r['dy']) < 0.1 and r['capas'] == 1, r)
        await clear()
        r = await ev("""async()=>{ const T=__T, C=T.CL(); await T.ptInsert({...T.PT_DEF,tipo:'rompe',area:'medida',an:120,al:80,pc:6,pf:4,esq:4}); const LN=T.ED.layers.find(L=>L.pz), B=T.ED.layers.find(L=>L.pat&&L.pat.rol==='borde'), P=await T.edPairBuild(), d=(P.svg.match(/corte-interior[^]*?d="([^"]*)"/)||[])[1]||'';
          return {capas:T.ED.layers.length, lineas:1+LN.p.more.length, abierto:!LN.p.closed, corte:!!(B.cut&&LN.cut), cadena:LN.chain===B.chain, subs:(d.match(/M/g)||[]).length, z:/Z/.test(d), curvas:(d.match(/C/g)||[]).length, dims:[P.dims.pw,P.dims.ph], primero:P.svg.indexOf('corte-interior')<P.svg.indexOf('id="corte"'), stl:(await T.edPairBuild({n:1})).R.length}; }""")
        check('(1.70) rompecabezas 6 × 4: 8 líneas de corte abiertas, con curvas, una sola pasada y antes que el borde; el borde mide 120 × 80',
              r['capas'] == 2 and r['lineas'] == 8 and r['abierto'] and r['corte'] and r['cadena'] and r['subs'] == 8 and not r['z'] and r['curvas'] == (3 * 6 + 5 * 4) * 3 and abs(r['dims'][0] - 120) <= 0.2 and abs(r['dims'][1] - 80) <= 0.2 and r['primero'] and r['stl'] == 1, r)
        await clear()
        r = await ev("""async()=>{ const T=__T, C=T.CL(), out=[];
          for(const sem of [1,2,3,4,5,6,7,8]) for(const [pest,vari] of [[22,40],[30,100],[10,0]]){ const o=await T.ptBuild({...T.PT_DEF,tipo:'rompe',area:'medida',an:150,al:100,pc:5,pf:4,esq:0,pest,vari,sem,sale:'sueltas',holg:0});
            const L=o.layers[0], R=[L.p.pts,...L.p.more].map(r=>T.ptPoly(r)), A=R.map(p=>Math.abs(C.Clipper.Area(p))/T.BQ/T.BQ), tot=A.reduce((a,b)=>a+b,0), full=150*100*(T.ED.ppi/25.4)**2, U=Math.abs(T.tplArea(T.bqNorm(R,C.PolyFillType.pftNonZero)));
            const cruces=R.some(p=>C.Clipper.SimplifyPolygon(p,C.PolyFillType.pftNonZero).length!==1);
            out.push(R.length===20 && Math.abs(tot/full-1)<0.002 && Math.abs(U/full-1)<0.002 && Math.min(...A)>full/20*0.4 && !cruces); }
          return out; }""")
        check('(1.70) rompecabezas: en 24 repartos salen siempre 20 piezas enteras, que llenan todo sin pisarse ni cruzarse', len(r) == 24 and all(r), r)
        await clear()
        r = await ev("""async()=>{ const T=__T, C=T.CL(), out=[]; for(const [k,pc,pf] of [['corazon',4,4],['estrella',5,5],['flor',4,4]]) for(const sem of [1,2,3]){ T.ED.layers.length=0; const L=T.ptPathLayer(T.ptFromClip(T.tplIcon(k,1000,1000,1600),1),true,{fill:T.tplFill('#d94f30'),sw:0},k); L.id=++T.ED.seq; T.ED.layers.push(L);
            const v={...T.PT_DEF,tipo:'rompe',area:'capa:'+L.id,pc,pf,sem}, a=await T.ptBuild(v), b=await T.ptBuild({...v,sale:'sueltas',holg:0}), Rg=await T.bqRegion(L,new Set()), full=T.tplArea(Rg), N=b.layers[0], R=[N.p.pts,...N.p.more].map(r=>T.ptPoly(r)), tot=R.reduce((s,p)=>s+Math.abs(C.Clipper.Area(p)),0)/T.BQ/T.BQ;
            const LN=a.layers.find(x=>x.pz), G=T.bqOffset(Rg,3,C.EndType.etClosedPolygon), dentro=[LN.p.pts,...LN.p.more].every(r=>T.ptPoly(r,false).every(q=>T.ptIn(q.X/T.BQ+LN.x,q.Y/T.BQ+LN.y,G)));
            // cortar de verdad: quitar las líneas (0,1 mm) a la forma y contar los trozos
            const cut=T.bqOffset([LN.p.pts,...LN.p.more].map(r=>T.ptPoly(r,false).map(q=>({X:q.X+LN.x*T.BQ,Y:q.Y+LN.y*T.BQ}))),0.6,C.EndType.etOpenSquare), tr=T.bqOp(Rg,cut,C.ClipType.ctDifference).filter(p=>C.Clipper.Area(p)>0 && C.Clipper.Area(p)/T.BQ/T.BQ>50).length;
            out.push({k,sem,n:a.n,tr,area:+(tot/full).toFixed(3),dentro,marca:a.markCut===L,pocas:a.layers.length}); } return out; }""")
        check('(1.70) rompecabezas de una forma cualquiera: las líneas no se salen, cortan justo las piezas que dice y el borde es el de la capa',
              all(x['n'] == x['tr'] and abs(x['area'] - 1) < 0.01 and x['dentro'] and x['marca'] and x['pocas'] == 1 for x in r), r)
        await clear()
        r = await ev("""async()=>{ const T=__T, C=T.CL(), out={}; for(const sh of ['circle','rect']){ T.ED.layers.length=0; T.ED.shape=sh; const c=document.createElement('canvas'); c.width=3200; c.height=sh==='circle'?1750:2400; const x=c.getContext('2d'); x.fillStyle='#3f7cc4'; x.fillRect(0,0,3200,2400);
            const I=T.edAddImgLayer(c,'foto',1000,1000,0); T.ED.sel=I.id; const v={...T.PT_DEF,tipo:'rompe',area:'capa:'+I.id,pc:5,pf:5,esq:0}, b=await T.ptBuild({...v,sale:'sueltas',holg:0}), N=b.layers[0], A=[N.p.pts,...N.p.more].reduce((s,r)=>s+Math.abs(C.Clipper.Area(T.ptPoly(r))),0)/T.BQ/T.BQ;
            const r=await T.ptInsert(v), LN=T.ED.layers.find(L=>L.pz), B=T.ED.layers.find(L=>L.pat&&L.pat.rol==='borde'), q=[LN.p.pts,...LN.p.more].flat(), P=await T.edPairBuild();
            out[sh]={n:r.o.n,area:+(A/(sh==='circle'?Math.PI*1e6:4e6)).toFixed(3),borde:[B.sh.kind,Math.round(B.sh.w),Math.round(B.sh.h),B.x,B.y],lejos:Math.max(...q.map(p=>sh==='circle'?Math.hypot(p.x+LN.x-1000,p.y+LN.y-1000):Math.max(Math.abs(p.x+LN.x-1000),Math.abs(p.y+LN.y-1000)))),pw:P.dims.pw}; } T.ED.shape='rect'; return out; }""")
        check('(1.70) rompecabezas: con una foto que se sale, se adapta al lienzo, redondo o rectangular (líneas y borde)',
              r['circle']['borde'] == ['ellipse', 2000, 2000, 1000, 1000] and r['rect']['borde'] == ['rect', 2000, 2000, 1000, 1000] and all(abs(x['area'] - 1) < 0.01 and x['lejos'] <= 1001 and abs(x['pw'] - 169.3) < 0.3 for x in r.values()) and r['rect']['n'] == 25 and 14 <= r['circle']['n'] <= 25, r)
        await clear()
        r = await ev("""async()=>{ const T=__T, C=T.CL(), out=[]; for(const est of ['milano','ondas']) for(const sem of [1,2,3,4,5,6]) for(const [pest,vari] of [[22,40],[30,100],[10,0]]){ const o=await T.ptBuild({...T.PT_DEF,tipo:'rompe',area:'medida',an:150,al:100,pc:5,pf:4,esq:0,est,pest,vari,sem,sale:'sueltas',holg:0}), L=o.layers[0], R=[L.p.pts,...L.p.more].map(r=>T.ptPoly(r)), full=150*100*(T.ED.ppi/25.4)**2;
            const A=R.map(p=>Math.abs(C.Clipper.Area(p))/T.BQ/T.BQ), U=Math.abs(T.tplArea(T.bqNorm(R,C.PolyFillType.pftNonZero))); out.push(R.length===20 && Math.abs(A.reduce((a,b)=>a+b,0)/full-1)<0.002 && Math.abs(U/full-1)<0.002 && Math.min(...A)>full/20*0.4); } return out; }""")
        check('(1.70) rompecabezas: cola de milano y ondas, siempre 20 piezas enteras sin pisarse', len(r) == 36 and all(r), r)
        await clear()
        r = await ev("""async()=>{ const T=__T, W=ms=>new Promise(r=>setTimeout(r,ms)), $=i=>document.getElementById(i), PV=window.__krPv.PV, c=document.createElement('canvas'); T.ED.shape='circle'; c.width=3200; c.height=1800; const x=c.getContext('2d'); x.fillStyle='#3f7cc4'; x.fillRect(0,0,3200,1800);
          const I=T.edAddImgLayer(c,'foto',1000,1000,0); T.ED.sel=I.id; const q=await T.ptInsert({...T.PT_DEF,tipo:'rompe',area:'capa:'+I.id,pc:5,pf:5}); T.ED.layers.forEach(L=>{ L.d3={on:true,t:3}; });   // como tras «Construir en 3D»
          await window.__krPv.pvOpen(); const o={n:q.o.n,p:PV.pieces.length,pz:!$('pvPz').hidden,all:$('pvAll').hidden,vis:T.ED.layers.every(L=>L.vis)};
          const g=PV.texCanvas.getContext('2d').getImageData(0,0,PV.texCanvas.width,PV.texCanvas.height).data; let rojo=0; for(let i=0;i<g.length;i+=4) if(g[i]>200&&g[i+1]<80&&g[i+2]<80) rojo++; o.rojo=rojo;
          const cv=$('pvCanvas'), b=cv.getBoundingClientRect(), X=b.left+b.width/2+15, Y=b.top+b.height/2+15, p=window.__krD3.pvPick(X,Y), E=t=>cv.dispatchEvent(new PointerEvent(t,{clientX:X,clientY:Y,pointerId:1,bubbles:true})); cv.setPointerCapture=()=>{}; E('pointerdown'); E('pointerup'); await W(900); o.sube=p&&p.at[2]>5; o.solo=PV.pieces.filter(p=>p.at[2]>1).length;
          $('pvPzGo').click(); await W(1500); o.libres=true; for(let i=0;i<PV.pieces.length;i++) for(let j=0;j<i;j++){ const A=PV.pieces[i],B=PV.pieces[j]; if(Math.hypot(A.c[0]+A.at[0]-B.c[0]-B.at[0],A.c[1]+A.at[1]-B.c[1]-B.at[1])<(A.dia+B.dia)/2*0.98) o.libres=false; } o.b1=$('pvPzGo').textContent;
          $('pvPzGo').click(); await W(1800); o.monta=PV.pieces.every(p=>p.at.every(v=>Math.abs(v)<0.3)); $('pvClose').click(); T.ED.shape='rect'; return o; }""")
        check('(1.70) vista 3D del rompecabezas: una ficha por pieza, sin líneas rojas; se levanta al tocarla, se desmonta sin pisarse y se vuelve a montar',
              r['n'] == r['p'] and r['pz'] and r['all'] and r['vis'] and r['rojo'] == 0 and r['sube'] and r['solo'] == 1 and r['libres'] and r['b1'] == 'Montar' and r['monta'], r)
        await clear()
        r = await ev("""async()=>{ const T=__T, M=(n,a)=>window.__krafstiMCP.llamar(n,a), tx=r=>r.content.map(c=>c.text||'').join(' '), F={}, A0=window.__krafstiApp;
          window.__krafstiApp={...(A0||{}),writePath:async(p,d)=>{ F[p]=d; },base:p=>p.split('/').pop(),dir:p=>p.split('/').slice(0,-1).join('/'),join:(...x)=>x.join('/')};
          T.ED.shape='circle'; const c=document.createElement('canvas'); c.width=1600; c.height=900; const x=c.getContext('2d'); x.fillStyle='#3f7cc4'; x.fillRect(0,0,1600,900);
          const a=await M('anadir_imagen',{base64:c.toDataURL(),ancho_mm:300}), id=T.ED.layers[0].id, b=await M('crear_patron',{tipo:'rompecabezas',donde:id}), v=await M('vista_3d',{}), e=await M('exportar',{formato:'laser_eufymake',ruta:'/tmp/k/puzle'});
          const ks=Object.keys(F), svg=F[ks.find(k=>/svg$/.test(k))]||'', png=F[ks.find(k=>/png$/.test(k))]; let px=null; if(png){ const im=await createImageBitmap(png instanceof Blob?png:new Blob([png])), k=document.createElement('canvas'); k.width=im.width; k.height=im.height; const g=k.getContext('2d'); g.drawImage(im,0,0); const at=(u,w)=>[...g.getImageData(Math.round(u*(im.width-1)),Math.round(w*(im.height-1)),1,1).data]; px=[at(0.06,0.06),at(0.94,0.94),at(0.5,0.5),at(0.02,0.5)]; let rojo=0; const d=g.getImageData(0,0,im.width,im.height).data; for(let i=0;i<d.length;i+=4) if(d[i+3]>100&&d[i]>200&&d[i+1]<80&&d[i+2]<80) rojo++; px.push(rojo); }
          window.__krafstiApp=A0; T.ED.shape='rect'; document.getElementById('pv3dDlg').open&&document.getElementById('pvClose').click(); return {err:[a,b,v,e].map(q=>!!q.isError),e:tx(e).slice(0,300),ks,dentro:/corte-interior/.test(svg),borde:/id="corte"/.test(svg),px,v:tx(v).slice(0,60)}; }""")
        check('(1.70) el asistente, de la foto al archivo: rompecabezas redondo, vista 3D y exportar; el PNG no lleva ni las líneas ni las esquinas que se salen',
              not any(r['err']) and len(r['ks']) == 2 and r['dentro'] and r['borde'] and r['px'][0][3] == 0 and r['px'][1][3] == 0 and r['px'][2][2] > 150 and r['px'][3][3] == 255 and r['px'][4] == 0 and 'Rompecabezas de' in r['v'], r)
        await clear()
        r = await ev("""async()=>{ const T=__T, M=window.__krafstiMCP, tx=r=>r.content.map(c=>c.text||'').join(' '); const f=await M.llamar('anadir_forma',{tipo:'rectangulo',ancho_mm:100,alto_mm:60,relleno:'#ffffff'}), id=T.ED.layers[0].id;
          const a=await M.llamar('crear_patron',{tipo:'rejilla',donde:id,agujeros:true,motivo:'corazón',tamano_mm:8}), n=T.ED.layers[0].p.more.length; const b=await M.llamar('crear_patron',{tipo:'rompecabezas',ancho_mm:90,alto_mm:60,para:'impresora_3d',grosor_mm:4});
          const P=T.ED.layers.find(L=>L.pat&&L.pat.rol==='piezas'), e=await M.llamar('crear_patron',{tipo:'nada'}), g=await M.llamar('guia',{buscar:'puzzle'}); return {n,a:tx(a),b:tx(b),t:P&&P.d3.t,piezas:P&&1+P.p.more.length,e:!!e.isError,g:tx(g).slice(0,200)}; }""")
        check('(1.70) el asistente: crear_patron hace mallas y rompecabezas para la impresora 3D, y la Guía lo explica', r['n'] > 10 and r['t'] == 4 and r['piezas'] == 12 and r['e'] and 'Rompecabezas' in r['g'], r)
        await clear()

        # ---------- (1.77) piezas 3D: OBJ y 3MF a STL ----------
        print('Piezas 3D a STL'); import struct as _st
        def lee_stl(b):   # medidas, volumen y si está cerrada (cada arista, una vez en cada sentido)
            n = _st.unpack('<I', b[80:84])[0]; assert len(b) == 84 + 50 * n; E = {}; vol = 0; Q = []
            for i in range(n):
                f = _st.unpack('<12f', b[84 + 50 * i:132 + 50 * i]); t = [tuple(round(v, 3) for v in f[k:k + 3]) for k in (3, 6, 9)]; Q += t; a, c, d = t
                vol += (a[0] * (c[1] * d[2] - c[2] * d[1]) - a[1] * (c[0] * d[2] - c[2] * d[0]) + a[2] * (c[0] * d[1] - c[1] * d[0])) / 6
                for u, v in ((a, c), (c, d), (d, a)): E[(u, v)] = E.get((u, v), 0) + 1
            return {'n': n, 'lo': [round(min(q[k] for q in Q), 2) for k in range(3)], 'hi': [round(max(q[k] for q in Q), 2) for k in range(3)], 'vol': round(vol, 1), 'cerrada': all(E.get((v, u), 0) == c for (u, v), c in E.items())}
        # una L de 30 x 20 x 10 (cara hueca de 6 puntos), con índices negativos, normales y color; volumen 4000
        L6 = [(0, 0), (30, 0), (30, 10), (10, 10), (10, 20), (0, 20)]
        OBJ = '# prueba\r\nmtllib a.mtl\r\no L\r\n' + ''.join(f'v {x} {y} {z}\r\n' for z in (0, 10) for x, y in L6) + 'vn 0 0 1\r\nusemtl rojo\r\nf 7//1 8//1 9//1 10//1 \\\r\n11//1 12//1\r\nf -7 -8 -9 -10 -11 -12\r\n' + ''.join(f'f {i + 1} {(i + 1) % 6 + 1} {(i + 1) % 6 + 7} {i + 7}\r\n' for i in range(6))
        CUBO = [(x, y, z) for z in (0, 1) for y in (0, 1) for x in (0, 1)]; CT = [(0, 2, 1), (1, 2, 3), (4, 5, 6), (5, 7, 6), (0, 1, 4), (1, 5, 4), (2, 6, 3), (3, 6, 7), (0, 4, 2), (2, 4, 6), (1, 3, 5), (3, 7, 5)]
        malla = '<mesh><vertices>' + ''.join(f'<vertex x="{x}" y="{y}" z="{z}"/>' for x, y, z in CUBO) + '</vertices><triangles>' + ''.join(f'<triangle v1="{a}" v2="{b_}" v3="{c}"/>' for a, b_, c in CT) + '</triangles></mesh>'
        def m3f(zip64=False, unidad='inch'):   # como los de Bambu: la malla en otro archivo, un modificador, una pieza en espejo y otra que no se imprime
            o = _io2.BytesIO(); z = _zip.ZipFile(o, 'w', _zip.ZIP_DEFLATED); NS = 'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" xmlns:p="http://schemas.microsoft.com/3dmanufacturing/production/2015/06"'
            A = {'_rels/.rels': '<Relationships xmlns="x"><Relationship Target="/3D/3dmodel.model" Id="r" Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>',
                 '3D/3dmodel.model': f'<?xml version="1.0"?><model unit="{unidad}" {NS}><metadata name="T">a &gt; b\'s</metadata><resources><object id="9" type="model"><components><component p:path="/3D/Objects/pieza_1.model" objectid="1" transform="2 0 0 0 1 0 0 0 1 0 0 0"/><component p:path="/3D/Objects/pieza_1.model" objectid="2"/></components></object></resources><build><item objectid="9"/><item objectid="9" transform="-1 0 0 0 1 0 0 0 1 10 0 0"/><item objectid="9" printable="0" transform="1 0 0 0 1 0 0 0 1 500 0 0"/></build></model>',
                 '3D/Objects/pieza_1.model': f'<model unit="{unidad}" {NS}><!-- <vertex x="9" --><resources><object id="1" type="model">{malla}</object><object id="2" type="other">{malla}</object></resources></model>'}
            for k, v in A.items():
                with z.open(k, 'w', force_zip64=zip64) as f: f.write(v.encode())
            z.close(); return o.getvalue()
        def z64(b):   # el mismo .zip, con el índice en zip64 (como los que escribe lib3mf)
            e = b.rfind(b'PK\x05\x06'); n, tam, ini = _st.unpack('<HII', b[e + 10:e + 20]); cd = b''; p_ = ini
            for _ in range(n):
                cs, us, nl, xl, cl = *_st.unpack('<II', b[p_ + 20:p_ + 28]), *_st.unpack('<HHH', b[p_ + 28:p_ + 34]); lo = _st.unpack('<I', b[p_ + 42:p_ + 46])[0]
                ex = _st.pack('<HHQQQ', 1, 24, us, cs, lo); cd += b[p_:p_ + 20] + b'\xff' * 8 + _st.pack('<HHH', nl, len(ex), 0) + b[p_ + 34:p_ + 42] + b'\xff' * 4 + b[p_ + 46:p_ + 46 + nl] + ex; p_ += 46 + nl + xl + cl
            f = ini + len(cd); return b[:ini] + cd + b'PK\x06\x06' + _st.pack('<QHHIIQQQQ', 44, 45, 45, 0, 0, n, n, len(cd), ini) + b'PK\x06\x07' + _st.pack('<IQI', 0, f, 1) + b'PK\x05\x06' + _st.pack('<HHHHIIH', 0, 0, 0xffff, 0xffff, 0xffffffff, 0xffffffff, 0)
        arch = lambda n, d: {'name': n, 'mimeType': '', 'buffer': d if isinstance(d, bytes) else d.encode()}
        await clear(); await pg.click('#tabConv'); (await pg.is_enabled('#cClear')) and await pg.click('#cClear'); await pg.click('label[for=cf-png]')
        await pg.set_input_files('#cFile', files=[arch('ele.obj', OBJ), arch('bambu.3mf', m3f()), arch('lib.3mf', z64(m3f(unidad='millimeter')))]); await espera(); await shot('177_piezas_a_stl')
        r = await ev("()=>[document.querySelector('input[name=cfmt]:checked').value,__T.CV.items.map(i=>i.err||[i.out.name,i.out.med,i.out.extra]),document.querySelector('#cDxfWrap label').textContent,document.getElementById('cDxfWrap').hidden,document.getElementById('cTamSec').hidden]"); S3 = [lee_stl(await sal(k)) for k in range(3)]
        check('(1.77) OBJ a STL: cambia solo a STL, cara hueca bien, cerrada, hacia fuera, en mm y lo avisa', r[0] == 'stl' and r[1][0][0] == 'ele.stl' and '30 × 20 × 10 mm · 20 tri' in r[1][0][1] and 'tomado como mm' in r[1][0][2] and 'colores' in r[1][0][2] and S3[0]['vol'] == 4000 and S3[0]['cerrada'] and r[2] == 'Unidades del OBJ' and not r[3] and r[4], [r, S3[0]])
        check('(1.77) 3MF de Bambu a STL: piezas en su sitio, en pulgadas, en espejo sin darse la vuelta, sin modificadores', S3[1]['n'] == 24 and S3[1]['lo'] == [0, 0, 0] and S3[1]['hi'] == [254, 25.4, 25.4] and abs(S3[1]['vol'] - 4 * 25.4 ** 3) < 5 and S3[1]['cerrada'] and 'modificadores' in r[1][1][2], [r[1][1], S3[1]])
        check('(1.77) 3MF con índice zip64', S3[2]['hi'] == [10, 1, 1] and S3[2]['vol'] == 4, [r[1][2], S3[2]])
        await pg.select_option('#cDxfU', '1000'); await espera(); u = [lee_stl(await sal(k))['hi'][0] for k in (0, 1)]
        await pg.select_option('#cDxfU', '0'); await pg.click('#cClear'); await pg.set_input_files('#cFile', files=[ADO]); await espera(); v = await ev("()=>[document.querySelector('input[name=cfmt]:checked').value,__T.CV.items[0].err]")
        check('(1.77) las unidades cambian el OBJ y no el 3MF; con otros archivos vuelve el formato de antes', u == [30000, 254] and v == ['png', ''], [u, v])
        await pg.click('[data-cv=stl]'); await pg.set_input_files('#cFile', files=[arch('roto.obj', 'v 0 0 0\nf 1 2 3'), arch('vacio.obj', 'hola'), arch('roto.3mf', 'no soy un zip'), arch('nan.obj', 'v 0 0 x\nv 1 0 0\nv 0 1 0\nf 1 2 3')]); await espera(); r = await ev("()=>__T.CV.items.map(i=>i.err)")
        check('(1.77) archivos rotos y dibujos: lo explica cada uno', all(r) and 'Componer' in r[0] and 'dañado' in r[1] and 'ninguna pieza' in r[2] and 'dañado' in r[3] and 'números' in r[4], r)
        await pg.click('#cClear'); await pg.click('label[for=cf-png]')
        r = await pg.evaluate("""async F=>{ const A0=window.__krafstiApp, G={}, by=s=>{ const b=atob(s),u=new Uint8Array(b.length); for(let i=0;i<b.length;i++) u[i]=b.charCodeAt(i); return u; }, M=async(n,a)=>{ const q=await window.__krafstiMCP.llamar(n,a); return [!!q.isError,q.content.map(c=>c.text||'').join(' ')]; };
          window.__krafstiApp={readPath:async p=>new File([by(F[p])],p.split('/').pop()),writePath:async(p,b)=>{ G[p]=b; },inv:async(n,a)=>{ if(!(a.ruta in F)&&!(a.ruta in G)) throw new Error('no'); return {}; },parent:p=>p.split('/').slice(0,-1).join('/'),base:p=>p.split('/').pop(),join:(a,b)=>a+'/'+b}; const o={};
          o.a=await M('convertir_archivos',{rutas:['/f/a.obj','/f/b.3mf'],formato:'stl',unidades_obj:'cm'}); o.b=await M('convertir_archivos',{rutas:['/f/a.obj'],formato:'png'}); o.g=await M('guia',{buscar:'pasar un obj de blender a stl'}); o.G=Object.keys(G); window.__krafstiApp=A0; return o; }""", {'/f/a.obj': _b64.b64encode(OBJ.encode()).decode(), '/f/b.3mf': _b64.b64encode(m3f()).decode()})
        check('(1.77) el asistente pasa a STL, dice la medida y encuentra la receta', not r['a'][0] and '300 × 200 × 100 mm' in r['a'][1] and '254 × 25,4' in r['a'][1] and r['b'][0] and r['G'] == ['/f/a.stl', '/f/b.stl'] and 'de OBJ o 3MF a STL' in r['g'][1].split('\n\n')[0], r)
        await pg.click('#tabEd'); await clear()

        # ---------- (1.78) plancha encajada y topper de pie ----------
        print('Encajar y de pie')
        MED = """async()=>{ const T=__T, C=T.CL(), G=await window.__krNest.nsGroups(), k=25.4/T.ED.ppi, R=[]; for(const g of G){ let r=[]; for(const A of g.M.filter(A=>g.cut?A.cut:true)) r=r.concat(await T.bqRegion(A,new Set())); R.push(T.bsOuter(r)); }
          let min=Infinity; for(let i=0;i<R.length;i++) for(let j=0;j<R.length;j++) if(i!==j) for(const p of R[i]) for(const a of p) for(const q of R[j]) for(let z=0;z<q.length;z++){ const u=q[z], v=q[(z+1)%q.length], dx=v.X-u.X, dy=v.Y-u.Y, t=Math.max(0,Math.min(1,((a.X-u.X)*dx+(a.Y-u.Y)*dy)/(dx*dx+dy*dy||1))); min=Math.min(min,Math.hypot(a.X-u.X-t*dx,a.Y-u.Y-t*dy)); }
          let pisa=0; for(let i=0;i<R.length;i++) for(let j=i+1;j<R.length;j++) if(T.bqOp(R[i],R[j],C.ClipType.ctIntersection).length) pisa++;
          const B=T.tplBox([].concat(...R)), m=v=>Math.round(v*k*100)/100; return {n:G.length,sep:m(min/T.BQ),pisa,caja:[m(B.x0),m(B.y0),m(B.x1),m(B.y1)]}; }"""
        pon = """v=>{ const $=i=>document.getElementById(i); __T.edPane('save'); $('nsW').value=v[0]; $('nsH').value=v[1]; $('nsGap').value=v[2]; $('nsMg').value=v[3]; $('nsEnc').checked=v[4]; $('nsRot').checked=true; }"""
        await clear(); await ev(mk, {'k': 'topper', 'vals': {'lote': 'Emilia\nZara\nMartina\nLeo'}}); await T("()=>{ window.__antes=JSON.stringify(__T.ED.layers.map(L=>[L.x,L.y,L.rot])); }")
        await ev(pon, [600, 600, 3, 5, True]); await pg.click('#nsGo'); await pg.wait_for_function("()=>/colocadas/.test(document.getElementById('nsInfo').textContent)&&!document.getElementById('nsGo').disabled", timeout=90000)
        a = await ev(MED); tx = await pg.text_content('#nsInfo'); await shot('178_encajadas'); jj = await T("async()=>(await window.__krNest.nsJig()).n")
        check('(1.78) encajar 4 toppers: no se pisan, guardan los 3 mm y el margen, y gastan bastante menos que en filas', a['n'] == 4 and a['pisa'] == 0 and 2.99 <= a['sep'] < 5 and min(a['caja'][:2]) >= 4.99 and max(a['caja'][2:]) <= 595.01 and 'ahorras' in tx and jj == 4, [a, tx[:260], jj])
        await T("()=>__T.edUndo()"); v = await T("()=>JSON.stringify(__T.ED.layers.map(L=>[L.x,L.y,L.rot]))===window.__antes")
        await clear(); await ev(mk, {'k': 'posavasos', 'vals': {}}); await ev(mk, {'k': 'llavero', 'vals': {'lote': 'Ana\nPedro\nLucas'}}); await add('[data-shape=star]'); await pg.wait_for_timeout(200)
        await ev(pon, [200, 80, 0, 0, True]); r = await T("async()=>{ const r=await window.__krNest.nsPlace(); return {n:r.n,out:r.out,msg:r.msg}; }"); await ev(pon, [600, 400, 0, 0, True]); r2 = await T("async()=>{ const r=await window.__krNest.nsPlace(); return {n:r.n,out:r.out}; }"); m2 = await ev(MED)
        check('(1.78) se deshace de una vez; avisa de lo que no cabe; con separación 0 tampoco se pisan, también una forma sin ✂', v and r['out'] >= 1 and 'Ojo' in r['msg'] and r2['out'] == 0 and m2['pisa'] == 0, [v, r, r2, m2])
        await clear(); await ev(mk, {'k': 'topper', 'vals': {}}); await pg.click('#edPv3d'); await pg.wait_for_timeout(2500); await shot('178_tarta')
        Q = "()=>{ const P=window.__krPv.PV, z=[]; P.pieces.forEach(p=>{ for(let i=2;i<p.m.pos.length;i+=3) z.push(p.m.pos[i]); }); let a=1e9,b=-1e9; z.forEach(v=>{ a=Math.min(a,v); b=Math.max(b,v); }); return {ver:document.getElementById('pvVer').value,modo:P.modo,deco:P.deco.length,a:Math.round(a),b:Math.round(b),msg:document.getElementById('pvMsg').textContent,col:!document.getElementById('pvTar').hidden,cam:[P.az,P.el],dos:2*document.getElementById('pvT').value,fondo:P.gl.isEnabled(P.gl.DEPTH_TEST),abajo:(()=>{ window.__krPv.pvDraw(); const c=document.getElementById('pvCanvas'), u=new Uint8Array(4); P.gl.readPixels(Math.round(c.width/2),Math.round(c.height*0.4),1,1,P.gl.RGBA,P.gl.UNSIGNED_BYTE,u); return [...u].slice(0,3); })()}; }"
        t1 = await T(Q); await pg.select_option('#pvVer', 'pie'); await pg.wait_for_timeout(1200); t2 = await T(Q); await shot('178_de_pie'); await pg.select_option('#pvVer', 'tumbada'); await pg.wait_for_timeout(1200); t3 = await T(Q); await pg.click('#pvClose')
        check('(1.78) un topper se abre clavado en la tarta (la estaca de 90 mm entra 7 de cada 10), y se puede ver de pie o tumbado', t1['modo'] == t1['ver'] == 'tarta' and t1['deco'] == 3 and t1['col'] and 'entran' in t1['msg'] and 104 - t1['a'] == int(t1['msg'].split('entran ')[1].split(' ')[0]) and t1['b'] > 150 and t1['fondo'] and t1['abajo'][1] > 195 and t2['abajo'][1] < 190 and t2['modo'] == 'pie' and t2['a'] == 0 and t2['deco'] == 0 and t3['modo'] == 'tumbada' and t3['b'] == t3['dos'] and t3['cam'][1] == 1, [t1, t2, t3])
        await clear(); await ev(mk, {'k': 'llavero', 'vals': {}}); await pg.click('#edPv3d'); await pg.wait_for_timeout(1500); l1 = await T(Q); await pg.select_option('#pvVer', 'tarta'); await pg.wait_for_timeout(1200); l2 = await T(Q); await pg.click('#pvClose'); await pg.click('#edPv3d'); await pg.wait_for_timeout(1200); l3 = await T(Q); await pg.click('#pvClose')
        check('(1.78) lo que no es un topper se ve tumbado; en la tarta avisa de que no hay estaca; al volver a abrir, tumbado', l1['modo'] == l3['modo'] == 'tumbada' and 'ninguna estaca' in l2['msg'] and l2['a'] == 104, [l1, l2, l3])
        r = await pg.evaluate("""async mk=>{ const M=async(n,a)=>{ const q=await window.__krafstiMCP.llamar(n,a); return [!!q.isError,q.content.map(c=>c.text||c.type).join(' ')]; }, o={}; __T.ED.layers.length=0; await (eval(mk))({k:'topper',vals:{lote:'Ana\\nEva'}});
          o.a=await M('colocar_en_plancha',{ancho_mm:400,alto_mm:300}); o.b=await M('colocar_en_plancha',{ancho_mm:400,alto_mm:300,encajar:false}); o.v=await M('vista_3d',{vista:'tarta'}); o.w=await M('vista_3d',{}); o.x=await M('vista_3d',{vista:'luna'}); o.g=await M('guia',{buscar:'encajar piezas para aprovechar material'}); o.h=await M('guia',{buscar:'ver topper en la tarta'}); return o; }""", mk)
        check('(1.78) el asistente encaja, coloca en filas y ve el topper en la tarta; la Guía lo explica', not any(r[k][0] for k in 'abvwgh') and 'ncajadas' not in r['b'][1] and 'Tarta de' in r['v'][1] and 'Tarta de' not in r['w'][1] and r['x'][0] and 'Muchas piezas' in r['g'][1][:80] and 'Ver la pieza en 3D' in r['h'][1], {k: v[1][:200] for k, v in r.items()})
        await T("()=>{ document.getElementById('edPairSheet').checked=false; }"); await clear()

        # ---------- (1.79) Bosquejo 3D ----------
        print('Bosquejo 3D')
        async def bq(q): return await ev("q=>{ const a=krBos.t().px(q), b=document.getElementById('bosSvg').getBoundingClientRect(); return [a[0]+b.left,a[1]+b.top]; }", q)
        async def bmov(q): x, y = await bq(q); await pg.mouse.move(x, y, steps=3)
        async def bcl(q): await bmov(q); await pg.mouse.down(); await pg.mouse.up()
        async def bt(t): await pg.click(f'#bosTools [data-bt={t}]')
        async def bst(): return await ev("()=>{ const t=krBos.t(), S=t.S, R=krBos.region(S), X=[].concat(...R.R); return {e:S.e.length,p:Object.keys(S.p).length,dof:t.dof,k:S.k.filter(k=>!k.vp).map(k=>k.t).join(' '),est:document.getElementById('bosEstado').textContent,av:document.getElementById('bosAviso').textContent,mal:document.getElementById('bosAviso').classList.contains('mal'),tool:t.tool,caja:X.length?[Math.min(...X.map(q=>q.X)),Math.min(...X.map(q=>q.Y)),Math.max(...X.map(q=>q.X)),Math.max(...X.map(q=>q.Y))].map(v=>Math.round(v/10)/100):null,area:Math.round(Math.abs(R.R.reduce((a,p)=>a+ClipperLib.Clipper.Area(p),0))/1e4)/100}; }")
        async def bmed(A, sitio, v=None):   # tocar lo que se mide, tocar el sitio del número y escribirlo
            await bt('med')
            for q in A: await bcl(q)
            await bcl(sitio)
            if v is not None and await pg.is_visible('#bosVal'): await pg.fill('#bosVal', str(v)); await pg.keyboard.press('Enter')
            return await bst()
        async def babre(e=9, ox=280, oy=90):
            await pg.click('#edBosBtn'); await pg.wait_for_function("()=>document.getElementById('bosAviso').textContent.startsWith('Ve tocando')", timeout=20000); await ev("v=>{ Object.assign(krBos.t().V,{e:v[0],ox:v[1],oy:v[2]}); }", [e, ox, oy])
        await clear(); await add('[data-shape=rect]'); await T("()=>__T.edPane('add')"); await babre()
        for q in ([-10, 0], [5, 0], [5, -43], [34, -43]): await bcl(q)
        await bt('arc'); await bcl([41, -36]); await bt('lin'); await bcl([48, -36]); await bcl([48, -39]); await bt('arc'); await bcl([37, -50]); await bt('lin')
        for q in ([0, -50], [0, -46], [-5, -46], [-5, -53], [-10, -53], [-10, -40], [0, -40], [0, -7], [-5, -7], [-5, -13], [-10, -13], [-10, 0]): await bcl(q)
        g0 = await bst(); await shot('179_gancho_ojo')
        check('(1.79) el gancho se dibuja entero con clics: cerrado, con sus lados rectos y sus arcos suaves puestos solos', g0['e'] == 19 and g0['est'].startswith('Cerrado') and g0['k'].count('tan') == 3 and g0['tool'] == 'sel', g0)
        G = [([[0, -25], [5, -25]], [14, -25], '5,3'), ([[-10, -6]], [-17, -6], 13.2), ([[-7.5, -13]], [-7.5, -18], 5.1), ([[-2.5, -7]], [-2.5, -11], 4.8)]
        for A, z, v in G: g1 = await bmed(A, z, v)
        pt = lambda i: ev("i=>{ const S=krBos.t().S, e=S.e[i[0]]; return S.p[e[i[1]]]; }", i)
        # desde aquí, lo que se toca se busca por el lado del dibujo (los puntos ya se han movido)
        async def mi(i):
            return await ev("i=>{ const S=krBos.t().S, e=S.e[i]; if(e.t==='l') return [(S.p[e.a][0]+S.p[e.b][0])/2,(S.p[e.a][1]+S.p[e.b][1])/2]; const c=S.p[e.c], w=krBos.barre(S,e); return [c[0]+e.r*Math.cos(w[0]+w[1]/2),c[1]+e.r*Math.sin(w[0]+w[1]/2)]; }", i)
        async def m2(ids, d, v):
            Q = [await (pt(i) if isinstance(i, tuple) else mi(i)) for i in ids]; cx = sum(q[0] for q in Q) / len(Q); cy = sum(q[1] for q in Q) / len(Q); return await bmed(Q, [cx + d[0], cy + d[1]], v)
        # lados: 0 arriba, 1 placa dcha, 2 brazo arriba, 3 arco, 4 punta, 5 punta dcha, 6 arco, 7 brazo abajo, 8 placa, 9 hueco, 10, 11 pestaña, 12 dorso, 13 puente, 14 placa, 15 hueco, 16, 17 pestaña, 18 dorso
        L = [([0, 15], [4, 9], 6.5), ([(18, 'b'), (12, 'b')], [-14, 0], 39.9), ([13, 9], [6, -9], 6.5), ([12], [-8, -2], 13.2), ([11], [0, -5], 5.1), ([9], [1, -10], 4.8), ([2, 7], [-9, -9], 7), ([(1, 'a'), (5, 'a')], [0, 26], 48.2), ([6], [7, -7], 10), ([(7, 'a'), (5, 'a')], [14, 0], 14), ([4], [0, 5], 7), ([2], [0, 7], 28.8)]
        for A, d, v in L: g1 = await m2(A, d, v); 
        async def elige(*Q):
            await bt('sel'); await bcl(Q[0])
            for q in Q[1:]: await pg.keyboard.down('Shift'); await bcl(q); await pg.keyboard.up('Shift')
        await m2([(0, 'a'), (7, 'b')], [-24, 0], 50); await elige(await pt((8, 'b')), await pt((14, 'a'))); await pg.click('[data-regla=v]'); g2 = await bst(); await shot('179_gancho_medido')
        check('(1.79) el gancho con sus medidas de calibre: todo medido (nada azul) y 63,4 mm de fondo', g2['dof'] == 0 and g2['est'] == 'Cerrado y con todo medido' and round(g2['caja'][2] - g2['caja'][0], 2) == 63.4 and g2['caja'][3] == 0 and round(g2['caja'][1], 2) == -53.1, [g1, g2])
        async def cota(v0, v1):   # cambiar una medida en la lista de la derecha
            i = await ev("v=>krBos.t().S.k.find(k=>k.t[0]==='d'&&Math.abs(k.v-v)<1e-6).id", v0); await pg.fill(f'#bosMeds [data-med={i}]', str(v1)); await pg.keyboard.press('Enter'); return await bst()
        a = await ev("()=>JSON.stringify(krBos.t().S.p)"); g3 = await cota(39.9, 42); d3b = await ev("a=>{ const S=krBos.t().S, A=JSON.parse(a), m=i=>S.p[i][1]-A[i][1], E=S.e; return [m(E[12].b),m(E[11].a),m(E[13].a),m(E[17].a),m(E[5].a)].map(v=>Math.round(v*100)/100); }", a)
        g4 = await cota(14, 5); gx = await cota(42, 60); g5 = await cota(60, 39.9)
        check('(1.79) al cambiar la separación entre pestañas, la de abajo baja entera y lo demás no se mueve; si no se puede, lo dice y no rompe nada', d3b == [-2.1, -2.1, -2.1, 0, 0] and g3['dof'] == 0 and g4['mal'] and 'no se puede formar' in g4['av'] and g4['caja'] == g3['caja'] and gx['mal'] and 'se cruza' in gx['av'] and gx['est'].startswith('El contorno se cruza') and g5['caja'] == g2['caja'], [d3b, g3, g4, gx, g5])
        g6 = await m2([0], [0, 8], 15); 
        check('(1.79) una medida de más se rechaza y lo explica', g6['mal'] and 'sobra' in g6['av'] and g6['dof'] == 0 and g6['k'] == g5['k'], g6)
        await pg.fill('#bosT', '7,2'); await pg.keyboard.press('Enter'); await pg.click('#bosFin'); await pg.wait_for_timeout(500)
        r = await T("""async()=>{ const T=__T, L=T.edSelL(), P=await T.d3Parts(false), R=await T.bqRegion(L,new Set()), b=T.tplBox(R), k=25.4/T.ED.ppi, X=await T.edBuildDxf(); return {ab:document.getElementById('bosDlg').open,n:T.ED.layers.length,t:L.type,d3:L.d3,cut:L.cut,w:Math.round((b.x1-b.x0)*k*100)/100,h:Math.round((b.y1-b.y0)*k*100)/100,arcos:(X.dxf.match(/\\n42\\r?\\n/g)||[]).length,z:P.parts.length,ed:!document.getElementById('edBosWrap').hidden,toast:document.getElementById('edToast').textContent}; }""")
        await T("()=>__T.edPane('layer')"); await shot('179_capa')
        check('(1.79) al terminar queda como una capa con 7,2 mm de grosor y corte ✂, a su medida, con arcos de verdad en DXF', not r['ab'] and r['n'] == 2 and r['d3'] == {'on': True, 't': 7.2} and r['cut'] and r['w'] == 63.4 and r['h'] == 53.1 and r['arcos'] >= 2 and r['ed'], r)
        # se vuelve a abrir, se guarda en el proyecto y se deshace
        x0 = await T("()=>{ const L=__T.edSelL(); return [L.x,L.y,JSON.stringify(L.p.pts).length]; }"); await pg.click('#edBosEdit'); await pg.wait_for_timeout(700); h1 = await bst(); await cota(48.2, 58.2); await pg.click('#bosFin'); await pg.wait_for_timeout(300)
        x1 = await T("()=>{ const T=__T, L=T.edSelL(), k=25.4/T.ED.ppi; return [T.ED.layers.length,Math.round((L.x)*k*100)/100,Math.round(L.y*k*100)/100]; }"); await T("()=>__T.edUndo()"); x2 = await T("()=>{ const L=__T.ED.layers[1]; return [L.x,L.y,JSON.stringify(L.p.pts).length]; }"); kk = await T("()=>25.4/__T.ED.ppi")
        check('(1.79) se reabre con sus medidas; al alargar el brazo, la placa no se mueve de sitio en el lienzo; y se deshace', h1['dof'] == 0 and h1['caja'] == g2['caja'] and x1[0] == 2 and abs(x1[1] - x0[0] * kk - 5) < 0.02 and abs(x1[2] - x0[1] * kk) < 0.02 and x2 == x0, [x0, x1, x2])
        await T("()=>{ const L=__T.ED.layers[1]; __T.ED.sel=L.id; L.s=2; __T.edSelChanged(); __T.edPane('layer'); }"); await ev("v=>{ window.__krA0=window.__krA0||window.krAsk; window.krAsk=async m=>{ window.__krM=m; return v; }; }", False); await pg.click('#edBosEdit'); await pg.wait_for_timeout(300); av = await ev('()=>window.__krM'); ab = await ev("()=>document.getElementById('bosDlg').open"); await pg.click('#edBosCopia'); r = await T("()=>{ const L=__T.edSelL(); return [__T.ED.layers.length,!!L.bos,!!__T.ED.layers[1].bos,L.type]; }")
        check('(1.79) avisa si la pieza se cambió fuera; «Llevar a Ilustración» deja una copia normal y conserva el bosquejo', 'fuera del bosquejo' in av and not ab and r == [3, False, True, 'path'], [av, ab, r])
        r = await T("""async()=>{ const T=__T, o={}; T.ED.layers=T.ED.layers.filter(L=>L.bos); const L0=T.ED.layers[0]; L0.s=1; const antes=JSON.stringify(L0.bos); o.txt=T.edProjectJSON(); T.ED.layers.length=0; await T.edLoadProject(o.txt,null); const L=T.ED.layers[0]; o.igual=!!L&&JSON.stringify(L.bos)===antes; o.marca=!!L&&T.bosMarca(L)===L.bos.marca; return o; }"""); gan = r.pop('txt', '')
        if SHOTS: (SHOTS / 'Gancho_de_panel.krafsti').write_text(gan, encoding='utf-8')
        check('(1.79) el bosquejo se guarda en el proyecto y vuelve igual', r['igual'] and r['marca'], r)
        # rectángulo y círculo escribiendo, centrar, redondear, iguales, teclado que no toca las capas
        await clear(); await add('[data-shape=rect]'); await T("()=>__T.edPane('add')"); await babre(5, 200, 500); await bt('rec'); await bcl([0, 0]); await bmov([60, 40]); await pg.keyboard.type('100x60'); await pg.keyboard.press('Enter'); q1 = await bst()
        await bt('cir'); await bcl([30, 22]); await bmov([34, 22]); await pg.keyboard.type('10'); await pg.keyboard.press('Enter'); q2 = await bst(); await bt('sel'); lb = await ev("()=>[...krBos.t().lib].length")
        await elige([35, 22], [20, 0], [20, 60]); await pg.click('[data-regla=cen]'); await elige([35, 30], [0, 10], [100, 10]); await pg.click('[data-regla=cen]'); q3 = await bst(); cc = await ev("()=>{ const S=krBos.t().S; return S.p[S.e.find(e=>e.t==='c').c].map(v=>Math.round(v*1e3)/1e3); }")
        check('(1.79) rectángulo «100x60» y círculo «10» escribiendo la medida; centrado entre los lados: todo fijo', q1['dof'] == 0 and q1['caja'] == [0, 0, 100, 60] and q2['dof'] == 2 and q3['dof'] == 0 and cc == [50, 30] and abs(q3['area'] - 5921.5) < 0.3, [q1, q2, lb, q3, cc])
        for c_ in ([0, 0], [100, 0], [100, 60], [0, 60]): await bt('red'); await bcl(c_); await pg.fill('#bosVal', '8'); await pg.keyboard.press('Enter')
        q4 = await bst(); await shot('179_placa'); w0 = await cota(100, 140); cc = await ev("()=>{ const S=krBos.t().S; return S.p[S.e.find(e=>e.t==='c').c].map(v=>Math.round(v*1e3)/1e3); }"); await bt('red'); await pg.keyboard.press('Escape')
        check('(1.79) cuatro esquinas redondeadas: la medida sigue yendo de esquina a esquina y el agujero, en el centro', q4['e'] == 9 and q4['dof'] == 0 and q4['caja'] == [0, 0, 100, 60] and abs(q4['area'] - (5921.5 - (4 - 3.14159) * 64)) < 0.5 and w0['caja'] == [0, 0, 140, 60] and cc == [70, 30], [q4, w0, cc])
        i = await ev("()=>{ const S=krBos.t().S; return S.e.findIndex(e=>e.f); }"); await elige(await mi(i)); await pg.keyboard.press('Delete'); q5 = await bst(); await pg.keyboard.press('Control+z'); q6 = await bst(); await pg.keyboard.press('Control+Shift+z'); q7 = await bst(); n = await T("()=>__T.ED.layers.length")
        check('(1.79) borrar un redondeo devuelve la esquina; Ctrl+Z y rehacer; Supr no borra las capas de Componer', q5['e'] == 8 and q5['est'].startswith('Cerrado') and q5['caja'] == [0, 0, 140, 60] and q6['e'] == 9 and q7['e'] == 8 and n == 1, [q5, q6, q7, n])
        await ev("v=>{ window.__krA0=window.__krA0||window.krAsk; window.krAsk=async m=>{ window.__krM=m; return v; }; }", False); await pg.click('#bosNo'); await pg.wait_for_timeout(200); av = await ev("()=>window.__krM+(document.getElementById('bosDlg').open?'':' (se cerró)')"); await ev("v=>{ window.__krA0=window.__krA0||window.krAsk; window.krAsk=async m=>{ window.__krM=m; return v; }; }", True); await pg.click('#bosNo'); await pg.wait_for_timeout(200); ab = await ev("()=>document.getElementById('bosDlg').open"); n = await T("()=>__T.ED.layers.length")
        # abierto, arrastrar para cerrar, cruce, medida en vertical/horizontal según el sitio
        await babre(5, 300, 450); 
        for q in ([0, 0], [40, 0], [40, 30], [10, 40]): await bcl(q)
        await pg.keyboard.press('Escape'); o1 = await bst(); fd = await pg.is_disabled('#bosFin'); await bt('sel'); x, y = await bq([10, 40]); await pg.mouse.move(x, y); await pg.mouse.down(); x, y = await bq([1, 1]); await pg.mouse.move(x, y, steps=12); await pg.mouse.up(); o2 = await bst()
        check('(1.79) salir pregunta; sin cerrar no deja terminar y lo dice; arrastrando la punta hasta la otra se cierra', 'sin guardar' in av and 'se cerró' not in av and not ab and n == 1 and 'Falta cerrar' in o1['est'] and fd and o2['est'].startswith('Cerrado') and o2['e'] == 3 and o2['area'] == 600, [av, o1, o2])
        o3 = await bmed([[0, 0], [40, 30]], [20, 45], 50); o4 = await bmed([[0, 0], [50, 30]], [70, 15], 35); await bt('sel'); await ev("()=>{ document.documentElement.dataset.theme='dark'; }"); await shot('179_triangulo'); await ev("()=>{ delete document.documentElement.dataset.theme; }")
        check('(1.79) entre dos puntos en diagonal, la medida es de ancho o de alto según dónde se ponga', o3['k'].split()[-1] == 'dx' and o4['k'].split()[-1] == 'dy' and o4['caja'] == [0, 0, 50, 35] and o4['dof'] == 0, [o3, o4])
        await pg.click('#bosNo'); await pg.wait_for_timeout(200); await ev('()=>{ window.krAsk=window.__krA0; }'); await clear()
        r = await pg.evaluate("""async()=>{ const M=async(n,a)=>{ const q=await window.__krafstiMCP.llamar(n,a); return [!!q.isError,q.content.map(c=>c.text||c.type).join(' ')]; }, o={}, T=__T;
          o.a=await M('crear_bosquejo',{nombre:'Soporte',grosor_mm:4,contornos:[{puntos:[{x:0,y:0,radio:5},{x:80,y:0,radio:5},{x:80,y:40},{x:0,y:40}]}],circulos:[{x:15,y:20,diametro:5,nombre:'tornillo 1'},{x:65,y:20,diametro:5}],medidas:[{nombre:'ancho',tipo:'horizontal',de:'1.1',a:'1.2'},{nombre:'alto',tipo:'vertical',de:'1.1',a:'1.4'},{nombre:'sobra',tipo:'vertical',de:'1.2',a:'1.3'},{nombre:'entre tornillos',tipo:'horizontal',de:'c1',a:'c2'},{tipo:'horizontal',de:'1.1',a:'c1'},{tipo:'vertical',de:'1.1',a:'c1'},{tipo:'vertical',de:'1.1',a:'c2'}]});
          const L=T.ED.layers[0], caja=async()=>{ const b=T.tplBox(await T.bqRegion(L,new Set())), k=25.4/T.ED.ppi; return [b.x1-b.x0,b.y1-b.y0].map(v=>Math.round(v*k*100)/100); }; o.c1=await caja(); o.h=L.p.more.length;
          o.b=await M('cambiar_bosquejo',{id:L.id,medidas:[{nombre:'Ancho',mm:120},{nombre:'entre tornillos',mm:90}],grosor_mm:6}); o.c2=await caja(); o.t=L.d3.t; o.x=await M('cambiar_bosquejo',{id:L.id,medidas:[{nombre:'ancho',mm:3}]}); o.c3=await caja(); o.y=await M('cambiar_bosquejo',{id:L.id,medidas:[{nombre:'nada',mm:3}]});
          o.v=await M('ver_diseno',{}); o.w=await M('vista_3d',{}); o.g=await M('guia',{buscar:'dibujar una pieza como en solidworks'}); o.z=await M('crear_bosquejo',{contornos:[{puntos:[{x:0,y:0},{x:10,y:10},{x:10,y:0},{x:0,y:10}]}]}); return o; }""")
        check('(1.79) el asistente crea una pieza con medidas, las cambia por su nombre y lo que no se puede lo explica', not r['a'][0] and r['c1'] == [80, 40] and r['h'] == 2 and 'sobra' in r['a'][1] and 'Todo queda medido' in r['a'][1] and not r['b'][0] and r['c2'] == [120, 40] and r['t'] == 6 and r['x'][0] and r['c3'] == [120, 40] and r['y'][0] and 'entre tornillos: 90 mm' in r['v'][1] and not r['w'][0] and 'Bosquejo 3D' in r['g'][1][:80] and r['z'][0] and 'cruza' in r['z'][1], {k: (v[1][:420] if isinstance(v, list) and len(v) == 2 and isinstance(v[1], str) else v) for k, v in r.items()})
        await clear()
        # cantos: bisel y redondeado
        def vol(T):
            E = {}; v = 0; Z = set(); X = []
            for t in T:
                a, c, d = [tuple(round(x, 4) for x in q) for q in t]; Z |= {a[2], c[2], d[2]}; X += [a, c, d]
                v += (a[0] * (c[1] * d[2] - c[2] * d[1]) - a[1] * (c[0] * d[2] - c[2] * d[0]) + a[2] * (c[0] * d[1] - c[1] * d[0])) / 6
                for q in ((a, c), (c, d), (d, a)): E[q] = E.get(q, 0) + 1
            return {'n': len(T), 'cerrada': all(E.get((b, a), 0) == c for (a, b), c in E.items()), 'vol': round(v, 1), 'z': [min(Z), max(Z)], 'caja': [round(max(q[k] for q in X) - min(q[k] for q in X), 2) for k in (0, 1)]}
        r = await ev("()=>{ const U=1000, P=a=>a.map(([x,y])=>({X:x*U,Y:y*U})); return krCanto.malla([P([[0,0],[40,0],[40,40],[0,40]]),P([[10,10],[10,30],[30,30],[30,10]])],U,5,{a:['b',1.5],d:null}).tris; }"); vm = vol(r)
        check('(1.79) en las esquinas de dentro, los dos biseles se juntan en una arista recta', vm['cerrada'] and vm['n'] == 48 and abs(vm['vol'] - 5730) < 0.2, vm)
        await T("()=>__T.edPane('add')"); await babre(5, 200, 500); await bt('rec'); await bcl([0, 0]); await bmov([60, 40]); await pg.keyboard.type('60x40'); await pg.keyboard.press('Enter'); await bt('cir'); await bcl([30, 20]); await bmov([34, 20]); await pg.keyboard.type('10'); await pg.keyboard.press('Enter'); await bt('sel')
        await pg.fill('#bosT', '6'); await pg.keyboard.press('Enter'); await pg.click('#bosCan summary'); await pg.select_option('#bosCanA', 'r'); await pg.fill('#bosCanAV', '2'); await pg.keyboard.press('Tab'); await pg.select_option('#bosCanD', 'b'); await pg.wait_for_timeout(500); c1 = await ev("()=>JSON.stringify(krBos.t().S.c)"); await shot('179_cantos')
        await pg.fill('#bosCanAV', '9'); await pg.keyboard.press('Tab'); a1 = await bst(); c2 = await ev("()=>JSON.stringify(krBos.t().S.c)"); await pg.click('#bosAtras'); c3 = await ev("()=>JSON.stringify(krBos.t().S.c)"); await pg.click('#bosDel'); await pg.click('#bosFin'); await pg.wait_for_timeout(400)
        r = await T("async()=>{ const P=await __T.d3Parts(false), Q=await __T.d3Parts(true,true), L=__T.edSelL(); return {c:JSON.stringify(L.d3.c),a:P.parts[0].tris,b:Q.parts[0].tris,dxf:(b=>(b.x1-b.x0)*25.4/__T.ED.ppi)(__T.tplBox(await __T.bqRegion(L,new Set())))}; }"); va, vb = vol(r['a']), vol(r['b'])
        check('(1.79) bisel y redondeado en el bosquejo: malla cerrada y a su medida, si no cabe dice cuánto, se deshace, y el corte no cambia', c1 == c2 == r['c'] == '{"a":["r",2],"d":["b",1],"ag":true}' and a1['mal'] and 'de 0,2 a 4,9 mm' in a1['av'] and '"b"' not in str(c3) and va['cerrada'] and vb['cerrada'] and va['z'] == [0, 6] and va['caja'] == [60, 40] and 13400 < va['vol'] < 13700 and abs(va['vol'] - vb['vol']) < 1 and abs(r['dxf'] - 60) < 0.1, [c1, a1['av'], c3, va, vb, r['dxf']])
        await pg.click('#edPv3d'); await pg.wait_for_timeout(1500); await shot('179_cantos_3d'); n3 = await ev("()=>window.__krPv.PV.pieces[0].m.n/3"); await pg.click('#pvClose'); await clear()
        await add('#edAddText'); await pg.wait_for_timeout(300); await T("()=>{ const L=__T.edSelL(); L.t.text='Hola'; __T.d3Set(L,{on:true,t:4}); __T.edPane('layer'); }"); await ev("()=>{ document.getElementById('edCan').open=true; }"); await pg.select_option('#edCanA', 'r'); await pg.wait_for_timeout(1200); u1 = await T("()=>JSON.stringify(__T.edSelL().d3)"); await pg.fill('#edCanAV', '40'); await pg.keyboard.press('Tab'); await pg.wait_for_timeout(1200); u2 = await T("()=>[JSON.stringify(__T.edSelL().d3),document.getElementById('edToast').textContent,document.getElementById('edCanAV').value]"); r = await T("async()=>(await __T.d3Parts(false)).parts[0].tris"); vt = vol(r); await pg.click('#edPv3d'); await pg.wait_for_timeout(1500); await shot('179_letras_3d'); await pg.click('#pvClose'); await T("()=>__T.edUndo()"); u3 = await T("()=>!!(__T.ED.layers[0].d3||{}).c")
        check('(1.79) también en letras, desde la pestaña Capa: cerradas, con aviso del máximo y deshacer', n3 == va['n'] and '"c":{"a":["r",' in u1 and u2[0] == u1 and 'puede ir de' in u2[1] and vt['cerrada'] and vt['n'] > 500 and vt['z'] == [0, 4] and not u3, [n3, u1, u2, vt, u3])
        await clear(); r = await pg.evaluate("""async()=>{ const M=async(n,a)=>{ const q=await window.__krafstiMCP.llamar(n,a); return [!!q.isError,q.content.map(c=>c.text||c.type).join(' ')]; }, o={}, T=__T;
          o.a=await M('crear_bosquejo',{grosor_mm:5,contornos:[{puntos:[{x:0,y:0},{x:40,y:0},{x:40,y:20},{x:0,y:20}]}],circulos:[{x:20,y:10,diametro:4}],cantos:{arriba:{tipo:'bisel',mm:1.2}}}); const L=T.ED.layers[0]; o.c=JSON.stringify(L.d3.c); o.b=await M('cambiar_bosquejo',{id:L.id,cantos:{abajo:{tipo:'bisel',mm:0.5},agujeros:false}}); o.d=JSON.stringify(L.d3.c); o.x=await M('cambiar_bosquejo',{id:L.id,cantos:{arriba:{tipo:'redondeado',mm:8}}}); o.e=await M('cambiar_capa',{id:L.id,cantos:{arriba:{tipo:'vivo'}}}); o.f=JSON.stringify(L.d3.c); o.v=await M('ver_diseno',{}); o.g=await M('guia',{buscar:'poner bisel a una pieza'}); return o; }""")
        check('(1.79) el asistente pone y quita cantos, y si no caben dice el máximo', not r['a'][0] and r['c'] == '{"a":["b",1.2],"d":null,"ag":true}' and r['d'] == '{"a":["b",1.2],"d":["b",0.5],"ag":false}' and r['x'][0] and 'como mucho' in r['x'][1] and r['f'] == '{"a":null,"d":["b",0.5],"ag":false}' and 'abajo bisel de 0,5 mm' in r['v'][1] and 'Bisel' in r['g'][1][:90], {k: (v[1][:300] if isinstance(v, list) else v) for k, v in r.items()})
        await clear()
        # revisión general: archivos ajenos, sinónimos de la Guía y memoria de la vista 3D
        r = await pg.evaluate("""async()=>{ const T=__T, X='red"></i></svg><img src=x onerror="window.__malo=1">'; window.__malo=0;
          document.querySelector('[data-shape=star]').click(); document.getElementById('edAddText').click(); const j=JSON.parse(T.edProjectJSON()), bien=JSON.stringify(j);
          j.doc.L[0].cut=false; Object.assign(j.doc.L[0].sh.fill,{c1:X,t:'raro'}); j.doc.L[0].sh.sc=X; j.doc.L[0].sh.sides=1e9; j.doc.L[1].t.color=X; j.doc.L[1].t.text='a <b> "c"'; j.doc.L[1].t.align=X; j.doc.Pal=[X,'#112233']; j.doc.W='x'; j.doc.L[1].x=null; j.doc.L.push(null);
          await T.edLoadProject(JSON.stringify(j),null); const P=T.edCutAsk(); document.getElementById('edCutNo').click(); await P; const S=await T.edBuildSvg(), tx=typeof S==='string'?S:S.svg; await new Promise(r=>setTimeout(r,120));
          const L=T.ED.layers, o={malo:window.__malo,n:L.length,c:[L[0].sh.fill.c1,L[0].sh.fill.t,L[0].sh.sides,L[1].t.color,L[1].t.text,L[1].t.align,L[1].x,T.ED.W],pal:T.ED.pal,svg:!new DOMParser().parseFromString(tx,'image/svg+xml').querySelector('parsererror')&&!tx.includes('onerror')};
          await T.edLoadProject(bien,null); const k=JSON.parse(T.edProjectJSON()), b=JSON.parse(bien); o.igual=JSON.stringify(k.doc)===JSON.stringify(b.doc); return o; }""")
        check('(1.79) un proyecto manipulado no ejecuta nada: los colores se revisan, el SVG sale sano y uno normal vuelve idéntico', r == {'malo': 0, 'n': 2, 'c': ['#888888', 'solid', 200, '#888888', 'a <b> "c"', 'center', 0, 1000], 'pal': ['#112233'], 'svg': True, 'igual': True}, r)
        n0 = len(NET); r = await pg.evaluate("""async()=>{ window.__malo=0; const G=__T.ivFromSvg(`<svg xmlns="http://www.w3.org/2000/svg" onload="window.__malo=1" width="50" height="50"><style>@import url(https://malo.example/a.css); .r{fill:#ff0000} *{background:url(https://malo.example/b.png)}</style><linearGradient id="g"><stop stop-color="#00ff00"/></linearGradient><image href="https://malo.example/c.png" width="9" height="9"/><rect class="r" width="20" height="20"/><rect x="25" fill="url(#g)" width="20" height="20"/></svg>`,{}); await new Promise(r=>setTimeout(r,300)); return [window.__malo,JSON.stringify(G).includes('#ff0000'),JSON.stringify(G).includes('#00ff00')]; }""")
        check('(1.79) un SVG ajeno no ejecuta nada ni pide nada a internet, y conserva sus colores', r == [0, True, True] and len(NET) == n0, [r, NET[n0:]])
        await clear(); await add('[data-shape=star]'); await T("()=>{ __T.d3Set(__T.edSelL(),{on:true,t:4}); }")
        r = await pg.evaluate("""async()=>{ const T=__T, K=WebGLRenderingContext.prototype, a=K.createBuffer, d=K.deleteBuffer, v=[]; let n=0; K.createBuffer=function(){ n++; return a.call(this); }; K.deleteBuffer=function(x){ if(x) n--; return d.call(this,x); };
          for(let i=0;i<3;i++){ await T.pvOpen(); await new Promise(r=>setTimeout(r,200)); v.push(n); document.getElementById('pvClose').click(); } K.createBuffer=a; K.deleteBuffer=d; return v; }""")
        check('(1.79) abrir la vista 3D muchas veces no acumula memoria', r[1] <= r[0] and r[2] == r[1], r)
        await clear()

        check('sin errores en la página', not ERRS, ERRS[:3])
        check('no pide nada a internet', not NET, NET[:3])
        await b.close()

asyncio.run(main())
print(f'\n{len(OK)} bien, {len(FAIL)} mal' + (': ' + ', '.join(FAIL) if FAIL else ''))
sys.exit(1 if FAIL else 0)
