import { init_planegcs_module, GcsWrapper } from "@salusoft89/planegcs";
// window.krGCS.abrir() → GcsWrapper listo. El .wasm va en base64 en <script id="krGcsWasm">
let P=null;
window.krGCS={abrir(){ return P||(P=(async()=>{ const b=Uint8Array.from(atob(document.getElementById('krGcsWasm').textContent.trim()),c=>c.charCodeAt(0));
  const mod=await new Promise((ok,ko)=>{ init_planegcs_module({print:()=>{},printErr:()=>{},locateFile:()=>"",instantiateWasm:(imp,cb)=>{ WebAssembly.instantiate(b,imp).then(r=>cb(r.instance,r.module)).catch(ko); return {}; }}).then(ok,ko); });
  return new GcsWrapper(new mod.GcsSystem()); })().catch(e=>{ P=null; throw e; })); }};
