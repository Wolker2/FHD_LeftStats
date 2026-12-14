#!/usr/bin/env python3
"""Build installable FHD_LeftStats_v1.0.zip from readable sources (pure Python 3 stdlib)."""
from __future__ import annotations

import json
import shutil
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "tools"))

import compile_srhd_dat as csd
import image_codec as ic

VERSION = "v1.0"
MOD_REL = Path("Mods") / "FHD_MODS" / "FHD_LeftStats"


def main() -> None:
    dist_dir = ROOT / "dist"
    stage_dir = dist_dir / "stage"
    if stage_dir.exists():
        shutil.rmtree(stage_dir)
    mod_dir = stage_dir / MOD_REL
    mod_dir.mkdir(parents=True, exist_ok=True)

    # 1. ModuleInfo.txt (CP1251 + CRLF)
    shutil.copy2(ROOT / "ModuleInfo.txt", mod_dir / "ModuleInfo.txt")

    # 2. Compile BlockPar & CacheData DAT files
    csd.build_bp(ROOT / "CFG" / "Main.txt", mod_dir / "CFG" / "Main.dat")
    csd.build_bp(ROOT / "CFG" / "Rus" / "Lang.txt", mod_dir / "CFG" / "Rus" / "Lang.dat")
    csd.build_bp(ROOT / "CFG" / "Eng" / "Lang.txt", mod_dir / "CFG" / "Eng" / "Lang.dat")
    csd.build_cache(ROOT / "CFG" / "CacheData.txt", mod_dir / "CFG" / "CacheData.dat")

    # 3. Encode PNG sprites into native GI files using exact mode per manifest
    manifest = json.loads((ROOT / "DATA" / "Image" / "gi_manifest.json").read_text(encoding="utf-8"))
    out_img_dir = mod_dir / "DATA" / "Image"
    out_img_dir.mkdir(parents=True, exist_ok=True)
    for gi_name, meta in manifest.items():
        png_path = ROOT / "DATA" / "Image" / meta["source"]
        gi_out = out_img_dir / gi_name
        rgba = ic.read_png(png_path)
        ic.write_gi(rgba, gi_out, mode=meta["mode"])
        ic.verify_gi(gi_out)

    # 4. Package ready-to-install ZIP
    zip_path = dist_dir / f"FHD_LeftStats_{VERSION}.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for f in sorted(mod_dir.rglob("*")):
            if f.is_file():
                zf.write(f, f.relative_to(stage_dir).as_posix())

    shutil.rmtree(stage_dir)
    print(f"Built {zip_path} ({zip_path.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
