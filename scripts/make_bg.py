#!/usr/bin/env python3
"""
make_bg.py - Genera el video de FONDO por escena: work/<slug>/bg/<id>.mp4 (1920x1080).

Tres modos:
  --mode card        (DEFAULT) tarjetas de marca renderizadas con Pillow (PNG) -> video.
                     Sin depender de drawtext/freetype en ffmpeg. Pipeline garantizado.
  --mode hyperframes Renderiza la composicion HyperFrames (work/<slug>/composition.html)
                     y la trocea por escena. Requiere `npx hyperframes` + el array SCENES
                     ya inyectado con start/duration coincidentes con las duraciones reales.
  --mode atlas       Genera una imagen por escena con Atlas Cloud y la anima con ffmpeg.
                     Requiere ATLASCLOUD_API_KEY. Es opt-in; card sigue siendo el default.

Requisito comun: cada escena en script.json debe tener "duration" (segundos), que el
orquestador rellena con ffprobe de los clips de avatar ya generados.

Uso:
  python3 scripts/make_bg.py --slug demo [--mode card|hyperframes|atlas]
"""
import argparse, glob, json, os, subprocess, sys, time
import urllib.error
import urllib.parse
import urllib.request

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
W, H, FPS = 1920, 1080, 30
BGDIR = "bg"
ATLAS_API_BASE = "https://api.atlascloud.ai/api/v1"
ATLAS_DEFAULT_MODEL = "bytedance/seedream-v5.0-lite"

FONT_DIRS = ["/System/Library/Fonts/Supplemental", "/Library/Fonts", "/System/Library/Fonts"]
def find_font(*names):
    for n in names:
        for d in FONT_DIRS:
            p = os.path.join(d, n)
            if os.path.exists(p):
                return p
    return None
FONT_BOLD = find_font("Arial Bold.ttf", "Helvetica.ttc", "Arial.ttf")
FONT_REG = find_font("Arial.ttf", "Helvetica.ttc", "Arial Bold.ttf")

def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.stderr.write(r.stderr[-3000:] + "\n")
        raise SystemExit("ffmpeg/hyperframes fallo")
    return r

def load_json(p):
    with open(p) as f:
        return json.load(f)

def hexrgb(c, default="#0b0f1a"):
    c = (c or default).lstrip("#")
    return tuple(int(c[i:i+2], 16) for i in (0, 2, 4))

def fnt(path, size):
    return ImageFont.truetype(path, size)

def wrap(draw, text, font, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def render_card_png(scene, cfg, out_png):
    brand = cfg.get("brand", {})
    bg = hexrgb(brand.get("bg_color", "#0b0f1a"))
    accent = hexrgb(brand.get("accent", "#3ddc97"))
    text_c = hexrgb(brand.get("text_color", "#ffffff"), "#ffffff")
    muted = (180, 185, 195)
    bv = scene.get("bg_visual", {}) or {}
    style = bv.get("style", "title_card")

    # Tamanos proporcionales -> funciona en 16:9 y 9:16.
    base = min(W, H)
    M = int(W * 0.08)
    HL = int(base * 0.092); SUB = int(base * 0.046); BUL = int(base * 0.05)
    barw = int(base * 0.157); barh = int(base * 0.0148); step = int(base * 0.096)

    img = Image.new("RGB", (W, H), bg)
    glow = Image.new("RGB", (W, H), bg)
    gd = ImageDraw.Draw(glow)
    gd.ellipse([W-int(W*0.34), -int(H*0.18), W+int(W*0.13), int(H*0.37)], fill=accent)
    img = Image.blend(img, glow, 0.10)
    d = ImageDraw.Draw(img)

    headline = bv.get("headline", "")
    subline = bv.get("subline", "")
    bullets = bv.get("bullets", []) or []

    if style == "fullbleed":
        f_h = fnt(FONT_BOLD, int(base * 0.11))
        lines = wrap(d, headline, f_h, W - 2*M)
        total_h = sum(f_h.size + 24 for _ in lines)
        y = (H - total_h)//2 - int(H*0.04)
        for ln in lines:
            tw = d.textlength(ln, font=f_h)
            d.text(((W-tw)//2, y), ln, font=f_h, fill=text_c)
            y += f_h.size + 24
        if subline:
            f_s = fnt(FONT_REG, SUB)
            tw = d.textlength(subline, font=f_s)
            d.text(((W-tw)//2, y+20), subline, font=f_s, fill=muted)
    else:
        ytop = int(H * 0.30)
        d.rounded_rectangle([M, ytop, M+barw, ytop+barh], radius=8, fill=accent)
        f_h = fnt(FONT_BOLD, HL)
        lines = wrap(d, headline, f_h, W - 2*M)
        y = ytop + int(barh*2.5)
        for ln in lines:
            d.text((M, y), ln, font=f_h, fill=text_c)
            y += f_h.size + 12
        if style == "bullets":
            f_b = fnt(FONT_BOLD, BUL)
            y = y + int(base*0.04)
            for b in bullets:
                d.rounded_rectangle([M, y+12, M+34, y+46], radius=8, fill=accent)
                d.text((M+64, y), b, font=f_b, fill=text_c)
                y += step
        elif subline:
            f_s = fnt(FONT_REG, SUB)
            d.text((M, y+24), subline, font=f_s, fill=muted)

    img.save(out_png)

def gen_card(scene, cfg, work):
    sid = scene["id"]
    dur = float(scene["duration"])
    bgdir = os.path.join(work, BGDIR); os.makedirs(bgdir, exist_ok=True)
    tmp = os.path.join(work, ".bgtmp"); os.makedirs(tmp, exist_ok=True)
    png = os.path.join(tmp, f"{sid}.png")
    out = os.path.join(bgdir, f"{sid}.mp4")
    render_card_png(scene, cfg, png)
    # PNG -> video con un suave zoom (Ken Burns) para que no sea estatico
    run(["ffmpeg", "-y", "-loop", "1", "-i", png, "-t", f"{dur:.3f}",
         "-vf", f"scale={W*1.06:.0f}:-1,zoompan=z='min(zoom+0.0006,1.06)':d={int(dur*FPS)}:"
                f"s={W}x{H}:fps={FPS},setsar=1",
         "-pix_fmt", "yuv420p", "-c:v", "libx264", "-crf", "20", out])
    print(f"  bg escena {sid} [card/{(scene.get('bg_visual') or {}).get('style','title_card')}] -> {dur:.2f}s")
    return out

def atlas_request(method, path, api_key, payload=None, timeout=60):
    data = None if payload is None else json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        f"{ATLAS_API_BASE}{path}",
        data=data,
        method=method,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "avatar-mix/atlas-backgrounds",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")[:1000]
        raise RuntimeError(f"Atlas Cloud HTTP {exc.code}: {detail}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Atlas Cloud network error: {exc.reason}") from exc

def atlas_data(payload):
    data = payload.get("data") if isinstance(payload, dict) else None
    return data if isinstance(data, dict) else payload

def atlas_prompt(scene, cfg):
    visual = scene.get("bg_visual", {}) or {}
    if visual.get("atlas_prompt"):
        return visual["atlas_prompt"]

    details = [visual.get("headline"), visual.get("subline")]
    details.extend(visual.get("bullets", []) or [])
    details = [str(value).strip() for value in details if str(value or "").strip()]
    subject = "; ".join(details) or scene.get("narration", "abstract editorial background")
    brand = cfg.get("brand", {})
    return (
        f"Editorial background for a presenter video about: {subject}. "
        f"Use background color {brand.get('bg_color', '#0b0f1a')} and accent color "
        f"{brand.get('accent', '#3ddc97')}. Leave generous negative space for an avatar overlay. "
        "Clean composition, high contrast, no people, no logos, no watermarks, no readable text."
    )

def poll_atlas(prediction_id, api_key, timeout, sleeper=time.sleep):
    deadline = time.monotonic() + timeout
    delay = 2
    path = f"/model/prediction/{urllib.parse.quote(prediction_id, safe='')}"
    while True:
        result = atlas_data(atlas_request("GET", path, api_key, timeout=60))
        status = str(result.get("status", "")).lower()
        if status in {"completed", "succeeded", "success"}:
            outputs = result.get("outputs") or result.get("output") or []
            if isinstance(outputs, str):
                outputs = [outputs]
            if not outputs:
                raise RuntimeError("Atlas Cloud completed without an output URL")
            return outputs[0]
        if status in {"failed", "error", "cancelled", "canceled"}:
            raise RuntimeError(f"Atlas Cloud generation failed: {result.get('error') or status}")
        if time.monotonic() >= deadline:
            raise TimeoutError(f"Atlas Cloud generation timed out after {timeout}s")
        sleeper(delay)
        delay = min(delay + 2, 10)

def download_atlas_image(url, destination):
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme != "https":
        raise RuntimeError("Atlas Cloud returned a non-HTTPS output URL")
    req = urllib.request.Request(url, headers={"User-Agent": "avatar-mix/atlas-backgrounds"})
    with urllib.request.urlopen(req, timeout=120) as response, open(destination, "wb") as output:
        output.write(response.read())

def gen_atlas(scene, cfg, work, api_key, model, poll_timeout):
    sid = scene["id"]
    dur = float(scene["duration"])
    size = "1600*2848" if H > W else "2848*1600"
    created = atlas_data(atlas_request("POST", "/model/generateImage", api_key, {
        "model": model,
        "prompt": atlas_prompt(scene, cfg),
        "size": size,
        "output_format": "png",
    }, timeout=120))
    prediction_id = created.get("id") or created.get("prediction_id")
    if not prediction_id:
        raise RuntimeError("Atlas Cloud response did not include a prediction id")

    image_url = poll_atlas(prediction_id, api_key, poll_timeout)
    bgdir = os.path.join(work, BGDIR); os.makedirs(bgdir, exist_ok=True)
    tmp = os.path.join(work, ".bgtmp"); os.makedirs(tmp, exist_ok=True)
    image_path = os.path.join(tmp, f"atlas_{sid}.png")
    out = os.path.join(bgdir, f"{sid}.mp4")
    download_atlas_image(image_url, image_path)
    run(["ffmpeg", "-y", "-loop", "1", "-i", image_path, "-t", f"{dur:.3f}",
         "-vf", f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},"
                f"zoompan=z='min(zoom+0.0004,1.04)':d={max(1, int(dur*FPS))}:s={W}x{H}:fps={FPS},setsar=1",
         "-pix_fmt", "yuv420p", "-c:v", "libx264", "-crf", "20", out])
    print(f"  bg escena {sid} [atlas/{model}] -> {dur:.2f}s")
    return out

HF_VER = "0.6.98"

def render_hyperframes(work, scenes):
    # Proyecto HyperFrames en work/<slug>/hf/ (scaffold con `npx hyperframes init` y
    # luego copiar templates/composition.html a hf/index.html e inyectar SCENES con
    # start acumulado + duration por escena).
    hf = os.path.join(work, "hf_9x16" if H > W else "hf")
    comp = os.path.join(hf, "index.html")
    if not os.path.exists(comp):
        raise SystemExit(f"Falta {comp}. Scaffold: `npx hyperframes init hf` dentro de {work} "
                         f"y copia templates/composition.html a hf/index.html con SCENES inyectado.")
    # Traer SIEMPRE lo último del registro (animaciones nuevas) — una vez por proyecto.
    if os.environ.get("HF_NO_SYNC") != "1" and not os.path.exists(os.path.join(hf, ".animations_synced")):
        sync = os.path.join(ROOT, "scripts", "sync_animations.py")
        if os.path.exists(sync):
            subprocess.run(["python3", sync, "--hf", hf])
            open(os.path.join(hf, ".animations_synced"), "w").close()
    print("› Renderizando HyperFrames…")
    subprocess.run(["npx", "--yes", f"hyperframes@{HF_VER}", "render"], cwd=hf, check=True)
    cands = glob.glob(os.path.join(hf, "renders", "*.mp4"))
    if not cands:
        raise SystemExit("HyperFrames no produjo MP4 en hf/renders/.")
    master = max(cands, key=os.path.getmtime)
    bgdir = os.path.join(work, BGDIR); os.makedirs(bgdir, exist_ok=True)
    start = 0.0
    for sc in scenes:
        dur = float(sc["duration"])
        out = os.path.join(bgdir, f"{sc['id']}.mp4")
        run(["ffmpeg", "-y", "-ss", f"{start:.3f}", "-t", f"{dur:.3f}", "-i", master,
             "-c:v", "libx264", "-crf", "19", "-pix_fmt", "yuv420p", out])
        print(f"  bg escena {sc['id']} [hyperframes @ {start:.2f}s] -> {dur:.2f}s")
        start += dur

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True)
    ap.add_argument("--mode", choices=["card", "hyperframes", "atlas"], default="card")
    ap.add_argument("--aspect", default="16:9", choices=["16:9", "9:16"],
                    help="16:9 (horizontal) o 9:16 (vertical/movil)")
    ap.add_argument("--atlas-model", default=ATLAS_DEFAULT_MODEL,
                    help="Modelo de imagen Atlas Cloud (solo --mode atlas)")
    ap.add_argument("--atlas-poll-timeout", type=int, default=300,
                    help="Segundos maximos de espera por imagen Atlas (default: 300)")
    args = ap.parse_args()

    global W, H, BGDIR
    W, H = (1080, 1920) if args.aspect == "9:16" else (1920, 1080)
    BGDIR = "bg_9x16" if args.aspect == "9:16" else "bg"

    work = os.path.join(ROOT, "work", args.slug)
    cfg = load_json(os.path.join(ROOT, "config", "avatar.json"))
    scenes = load_json(os.path.join(work, "script.json"))["scenes"]
    for sc in scenes:
        if "duration" not in sc:
            raise SystemExit(f"Escena {sc['id']} sin 'duration'. Mide el clip de avatar "
                             f"con ffprobe y rellena script.json antes de generar fondos.")

    if args.mode == "card":
        if not FONT_BOLD:
            raise SystemExit("No se encontro fuente TTF (Arial/Helvetica).")
        for sc in scenes:
            gen_card(sc, cfg, work)
    elif args.mode == "hyperframes":
        render_hyperframes(work, scenes)
    else:
        api_key = os.environ.get("ATLASCLOUD_API_KEY", "").strip()
        if not api_key:
            raise SystemExit("Falta ATLASCLOUD_API_KEY para --mode atlas.")
        for sc in scenes:
            gen_atlas(sc, cfg, work, api_key, args.atlas_model, args.atlas_poll_timeout)
    print("✓ Fondos generados en", os.path.join(work, BGDIR))

if __name__ == "__main__":
    main()
