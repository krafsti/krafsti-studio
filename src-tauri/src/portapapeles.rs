// (1.51) Pegar imágenes en la aplicación.
// En Linux, WebKitGTK no entrega a la página la imagen copiada (el evento «paste» llega sin ella),
// así que la aplicación lee el portapapeles por su cuenta con arboard:
// - una imagen copiada (navegador, captura de pantalla…) → PNG;
// - archivos copiados en la carpeta → sus rutas (la página los lee con «leer_archivo»);
// - texto (por ejemplo, la dirección de una imagen) → la página decide si lo descarga con «descargar_imagen».

use serde::Serialize;
use std::io::Read;

#[derive(Serialize)]
pub struct Contenido {
    /// «imagen», «archivos», «texto» o «nada»
    tipo: String,
    archivos: Vec<String>,
    texto: String,
}

fn png_de(img: &arboard::ImageData) -> Result<Vec<u8>, String> {
    let mut out = Vec::new();
    {
        let mut enc = png::Encoder::new(&mut out, img.width as u32, img.height as u32);
        enc.set_color(png::ColorType::Rgba);
        enc.set_depth(png::BitDepth::Eight);
        let mut w = enc.write_header().map_err(|e| e.to_string())?;
        w.write_image_data(&img.bytes).map_err(|e| e.to_string())?;
    }
    Ok(out)
}

/// Qué hay copiado. Si es una imagen no la manda aquí (va por «portapapeles_imagen», en binario).
#[tauri::command]
pub fn portapapeles_contenido() -> Contenido {
    let nada = || Contenido { tipo: "nada".into(), archivos: vec![], texto: String::new() };
    let Ok(mut cb) = arboard::Clipboard::new() else { return nada() };
    if let Ok(lista) = cb.get().file_list() {
        let v: Vec<String> = lista.iter().map(|p| p.to_string_lossy().into_owned()).collect();
        if !v.is_empty() {
            return Contenido { tipo: "archivos".into(), archivos: v, texto: String::new() };
        }
    }
    if cb.get_image().is_ok() {
        return Contenido { tipo: "imagen".into(), archivos: vec![], texto: String::new() };
    }
    if let Ok(t) = cb.get_text() {
        let t = t.trim().to_string();
        if !t.is_empty() {
            return Contenido { tipo: "texto".into(), archivos: vec![], texto: t };
        }
    }
    nada()
}

/// La imagen copiada, como PNG.
#[tauri::command]
pub fn portapapeles_imagen() -> Result<tauri::ipc::Response, String> {
    let mut cb = arboard::Clipboard::new().map_err(|e| format!("No se pudo abrir el portapapeles: {e}"))?;
    let img = cb.get_image().map_err(|_| "No hay ninguna imagen copiada.".to_string())?;
    Ok(tauri::ipc::Response::new(png_de(&img)?))
}

/// Descarga una imagen de internet (la dirección que se copió). Solo http/https, solo imágenes, hasta 40 MB.
#[tauri::command]
pub fn descargar_imagen(url: String) -> Result<tauri::ipc::Response, String> {
    if !(url.starts_with("http://") || url.starts_with("https://")) {
        return Err("No es una dirección de internet.".into());
    }
    let r = ureq::get(&url)
        .timeout(std::time::Duration::from_secs(30))
        .call()
        .map_err(|e| format!("No se pudo descargar: {e}"))?;
    let tipo = r.content_type().to_string();
    if !tipo.starts_with("image/") {
        return Err(format!("Esa dirección no es una imagen ({tipo})."));
    }
    let mut v = Vec::new();
    r.into_reader()
        .take(40 * 1024 * 1024 + 1)
        .read_to_end(&mut v)
        .map_err(|e| format!("No se pudo descargar: {e}"))?;
    if v.len() > 40 * 1024 * 1024 {
        return Err("La imagen pesa más de 40 MB.".into());
    }
    Ok(tauri::ipc::Response::new(v))
}
