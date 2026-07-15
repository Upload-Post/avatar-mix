"""
overlay_captures.py - Superpone capturas de pantalla (mp4) sobre los fondos ya
renderizados por make_bg.py, dentro de la zona .capzone que dibuja el index.html.

Para cada escena de script.json con bg_visual.capture:
  bg/<id>.mp4 (o bg_9x16) + work/<slug>/<capture> -> mismo bg/<id>.mp4 (in-place)
  - La captura se escala a la zona (con inset para respetar el borde del frame),
    se mantiene en el ultimo frame si es mas corta que la escena (tpad clone),
    y entra a partir de t=1.2s (cuando la capzone ya ha terminado su animacion).

Las zonas [x,y,w,h] se leen de bg_visual.zone_16x9 / zone_9x16 (coords del canvas).

Uso: python3 scripts/overlay_captures.py --slug <slug> --aspect 16:9|9:16
"""
import argparse, json, os, subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True)
    ap.add_argument("--aspect", default="16:9", choices=["16:9", "9:16"])
    args = ap.parse_args()

    work = os.path.join(ROOT, "work", args.slug)
    bgdir = os.path.join(work, "bg_9x16" if args.aspect == "9:16" else "bg")
    zkey = "zone_9x16" if args.aspect == "9:16" else "zone_16x9"
    scenes = json.load(open(os.path.join(work, "script.json")))["scenes"]

    for sc in scenes:
        bv = sc.get("bg_visual") or {}
        cap = bv.get("capture")
        if not cap:
            continue
        zone = bv.get(zkey)
        if not zone:
            print(f"  escena {sc['id']}: sin {zkey}, salto"); continue
        x, y, w, h = zone
        inset = 10
        iw, ih = w - 2 * inset, h - 2 * inset
        bg = os.path.join(bgdir, f"{sc['id']}.mp4")
        capp = os.path.join(work, cap)
        out = bg + ".tmp.mp4"
        dur = float(sc["duration"])
        vf = (f"[1:v]tpad=start_duration=1.2:start_mode=clone:stop_mode=clone:stop_duration=600,"
              f"scale={iw}:{ih}:force_original_aspect_ratio=increase,crop={iw}:{ih},setsar=1[cap];"
              f"[0:v][cap]overlay={x + inset}:{y + inset}:enable='gte(t,1.2)'[v]")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", bg, "-i", capp,
                        "-filter_complex", vf, "-map", "[v]", "-t", f"{dur:.3f}",
                        "-c:v", "libx264", "-crf", "19", "-pix_fmt", "yuv420p", out], check=True)
        os.replace(out, bg)
        print(f"  escena {sc['id']}: {os.path.basename(cap)} -> {os.path.basename(bgdir)}/{sc['id']}.mp4 @ {zone}")

    print("✓ capturas superpuestas")

if __name__ == "__main__":
    main()
