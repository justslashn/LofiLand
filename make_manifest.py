import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PACKS_DIR = ROOT / "packs"

STEMS = ["drums", "bass", "chords", "melody"]

# Keep alternate recordings on disk without bringing them back into rotation.
EXCLUDED = {
  "lofi": {"drums_loop_08.ogg", "melody_loop_02.ogg"},
  "deepfi": {f"bass_loop_{i:02}.ogg" for i in (3, 4, 5, 6)},  # 110 BPM in an 80 BPM pack
  "spacehop": {f"drums_loop_{i:02}.ogg" for i in (2, 4, 6, 8, 10, 12, 14, 15, 16, 17)}
              | {"chords_loop_04.ogg", "bass_loop_02.ogg", "bass_loop_03.ogg", "bass_loop_04.ogg"},
}

def natural_key(s: str):
  # sort loop_01 before loop_10
  return [int(t) if t.isdigit() else t.lower() for t in re.split(r"(\d+)", s)]

def build_pack_manifest(pack_path: Path):
  manifest = {}
  for stem in STEMS:
    files = sorted(
      [p.name for p in pack_path.glob(f"{stem}_loop_*.ogg")
       if p.name not in EXCLUDED.get(pack_path.name, ())],
      key=natural_key
    )
    if files:
      manifest[stem] = files
  return manifest

def main():
  if not PACKS_DIR.exists():
    raise SystemExit("No packs/ folder found next to this script.")

  for pack in sorted([p for p in PACKS_DIR.iterdir() if p.is_dir()], key=lambda p: p.name):
    manifest = build_pack_manifest(pack)
    out = pack / "manifest.json"
    out.write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
    print(f"Wrote {out} ({sum(len(v) for v in manifest.values())} stem files listed)")

if __name__ == "__main__":
  main()
