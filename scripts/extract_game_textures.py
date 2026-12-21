"""Pull the clue panels out of the game demo as native textures.

The repository ships the clue images only as the JPEGs the website serves:
camera screenshots taken inside the game, at an angle, recompressed. The Unity
demo contains the same panels as their source Texture2D assets -- flat, 768x1024
or larger, lossless. That is a strictly better source for every pixel-level
reading, and it is what let this analysis separate ink colours and read the
cursive doodles on the clue 8 panel that are pure noise in the JPEG.

The demo itself is not committed here (134 MB, third-party; puzzle.json records
why). This script reproduces the extraction from a local copy of it.

Usage:
    pip install UnityPy pillow
    # download the demo (Google Drive id 15B7i1EU7OUpc1SXYmSccRLDku4199cSB),
    # unzip it, then point this at its _Data folder:
    python scripts/extract_game_textures.py "<...>/P2G Treasure Hunt (Gameplay Demo)_Data" out/

Textures of interest, confirmed present (name, size):
    imagine 768x1024, scramble 768x1024, wasd 768x1024, chess 768x1024,
    wonders 768x1024, tower 768x1024 (the clue 8 / sky panel),
    computer_screen 2438x1920 (the full encryption scheme).
"""
import os
import re
import sys

import UnityPy

WANTED = re.compile(
    r"^(imagine|scramble|wasd|chess|wonders|tower|computer_screen|beach|ship|sky)$",
    re.I,
)


def main(data_dir, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    saved = []
    for fn in sorted(os.listdir(data_dir)):
        if fn.endswith((".resS", ".resource")):
            continue
        if not (fn.startswith(("level", "sharedassets", "resources.assets"))):
            continue
        path = os.path.join(data_dir, fn)
        if not os.path.isfile(path):
            continue
        try:
            env = UnityPy.load(path)
        except Exception as exc:
            print(f"skip {fn}: {exc}")
            continue
        for obj in env.objects:
            if obj.type.name != "Texture2D":
                continue
            try:
                data = obj.read()
            except Exception:
                continue
            name = getattr(data, "m_Name", "") or ""
            if WANTED.match(name):
                try:
                    img = data.image
                    img.save(os.path.join(out_dir, f"{name}.png"))
                    saved.append((name, img.size))
                    print(f"saved {name}.png {img.size} from {fn}")
                except Exception as exc:
                    print(f"fail {name}: {exc}")
    print(f"\n{len(saved)} clue textures written to {out_dir}")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2])
