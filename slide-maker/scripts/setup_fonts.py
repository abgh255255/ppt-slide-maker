#!/usr/bin/env python3
"""Install the bundled Vazirmatn + Poppins fonts for the current user (no admin).

PowerPoint renders the deck with these families. Run once per machine before building
or previewing. On Linux/macOS the fonts are copied to the user font directory.
"""
from __future__ import annotations
import os, shutil, sys, ctypes
from pathlib import Path

HERE = Path(__file__).resolve().parent
FONT_DIR = HERE.parent / "assets" / "fonts"
FAMILIES = {
    "Vazirmatn": ["Regular", "Medium", "SemiBold", "Bold", "ExtraBold", "Black"],
    "Poppins": ["Regular", "Medium", "SemiBold", "Bold"],
}


def _win_dst() -> Path:
    return Path(os.environ["LOCALAPPDATA"]) / "Microsoft" / "Windows" / "Fonts"


def install_windows() -> list[str]:
    import winreg
    dst = _win_dst()
    dst.mkdir(parents=True, exist_ok=True)
    reg_path = r"Software\Microsoft\Windows NT\CurrentVersion\Fonts"
    installed = []
    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, reg_path) as key:
        for fam, weights in FAMILIES.items():
            for w in weights:
                src = FONT_DIR / f"{fam}-{w}.ttf"
                if not src.exists():
                    continue
                target = dst / src.name
                try:
                    if not target.exists() or target.read_bytes() != src.read_bytes():
                        shutil.copy2(src, target)
                except PermissionError:
                    # Font already loaded by a running app; keep existing file.
                    pass
                label = f"{fam} {w} (TrueType)" if w not in ("Regular", "Bold") else f"{fam} {w} (TrueType)"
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
    for fam, weights in FAMILIES.items():
        for w in weights:
            src = FONT_DIR / f"{fam}-{w}.ttf"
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
