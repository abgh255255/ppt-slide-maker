#!/usr/bin/env python3
"""Install the bundled Vazirmatn / Estedad / Poppins / Fraunces fonts for the current user (no admin).

PowerPoint renders the deck with these families. Run once per machine before building
or previewing. On Linux/macOS the fonts are copied to the user font directory.

Bundled faces
-------------
* Vazirmatn — Persian body text (Regular → Black)
* Estedad Display / Estedad Display Black — Persian display headlines (OFL)
* Poppins — Latin body text
* Fraunces Display — Latin serif display numbers / accents (OFL)
"""
from __future__ import annotations
import os, shutil, sys, ctypes
from pathlib import Path

HERE = Path(__file__).resolve().parent
FONT_DIR = HERE.parent / "assets" / "fonts"

# (file stem, registry label) — order is stable so re-runs update in place.
FACES: list[tuple[str, str]] = [
    *[(f"Vazirmatn-{w}", f"Vazirmatn {w} (TrueType)") for w in ("Regular", "Medium", "SemiBold", "Bold", "ExtraBold", "Black")],
    *[(f"Poppins-{w}", f"Poppins {w} (TrueType)") for w in ("Regular", "Medium", "SemiBold", "Bold")],
    ("EstedadDisplay-Bold", "Estedad Display Bold (TrueType)"),
    ("EstedadDisplayBlack-Regular", "Estedad Display Black Regular (TrueType)"),
    ("FrauncesDisplay-Regular", "Fraunces Display Regular (TrueType)"),
    ("FrauncesDisplay-Bold", "Fraunces Display Bold (TrueType)"),
]


def _win_dst() -> Path:
    return Path(os.environ["LOCALAPPDATA"]) / "Microsoft" / "Windows" / "Fonts"


def install_windows() -> list[str]:
    import winreg
    dst = _win_dst()
    dst.mkdir(parents=True, exist_ok=True)
    reg_path = r"Software\Microsoft\Windows NT\CurrentVersion\Fonts"
    installed = []
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, reg_path) as key:
        for stem, label in FACES:
            src = FONT_DIR / f"{stem}.ttf"
            if not src.exists():
                continue
            target = dst / src.name
            try:
                if not target.exists() or target.read_bytes() != src.read_bytes():
                    shutil.copy2(src, target)
            except PermissionError:
                # Font already loaded by a running app; keep existing file.
                pass
            winreg.SetValueEx(key, label, 0, winreg.REG_SZ, str(target))
            try:
                ctypes.windll.gdi32.AddFontResourceW(str(target))
            except Exception:
                pass
            installed.append(label)
    try:
        ctypes.windll.user32.SendNotifyMessageW(0xFFFF, 0x001D, 0, 0)  # WM_FONTCHANGE
    except Exception:
        pass
    return installed


def install_unix() -> list[str]:
    if sys.platform == "darwin":
        dst = Path.home() / "Library" / "Fonts"
    else:
        dst = Path.home() / ".local" / "share" / "fonts"
    dst.mkdir(parents=True, exist_ok=True)
    installed = []
    for stem, _label in FACES:
        src = FONT_DIR / f"{stem}.ttf"
        if src.exists():
            shutil.copy2(src, dst / src.name)
            installed.append(src.name)
    return installed


def main() -> int:
    installed = install_windows() if os.name == "nt" else install_unix()
    print(f"Installed {len(installed)} font faces from {FONT_DIR}")
    for name in installed:
        print("  -", name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
