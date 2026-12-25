"""Writes the texture import settings the 3D renderer needs (mipmaps, VRAM formats).

    python configure_imports.py <project>/assets/textures

Run once after `godot --headless --import` has created the .import files, then import
again. Only needed when a texture is added; the results are committed.
"""
import re
import sys
from pathlib import Path

for path in Path(sys.argv[1]).glob("*.webp.import"):
    text = path.read_text()
    values = {"compress/mode": "2", "mipmaps/generate": "true", "detect_3d/compress_to": "0",
              "compress/normal_map": "1" if "_normal" in path.name else "2",
              "roughness/mode": "1", "process/size_limit": "0"}
    if path.name.startswith("noise"):
        values |= {"compress/mode": "0", "compress/normal_map": "2"}
    for key, value in values.items():
        text = re.sub(rf"^{re.escape(key)}=.*$", f"{key}={value}", text, flags=re.M)
    path.write_text(text)
print("texture imports configured")
