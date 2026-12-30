#!/usr/bin/env python3
"""Find, download and cache commercially usable photos, with automatic art fallback.

Providers (in order): Unsplash (only if UNSPLASH_ACCESS_KEY is set), Openverse
(no key, CC0 / CC-BY / CC-BY-SA / PDM), Wikimedia Commons (no key). Every downloaded
photo is saved to a cache and its attribution is written to ``image_credits.json`` by
the asset manager. If all providers fail, callers can fall back to :mod:`art`.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import time
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import Any

import requests
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
PHOTO_CACHE = ROOT / "assets" / "_cache" / "photos"
UA = "slide-maker-skill/1.0 (educational presentation builder)"
ALLOWED_LICENSES = {"cc0", "pdm", "by", "by-sa"}
LICENSE_RANK = {"cc0": 0, "pdm": 0, "by": 1, "by-sa": 2}
SEARCH_DAY_FILE = ROOT / "assets" / "_cache" / ".openverse_day.json"
SEARCH_DAY_LIMIT = 9

_SESSION = requests.Session()
_SESSION.headers.update({"User-Agent": UA})


@dataclass
class Photo:
    path: str
    query: str
    title: str = ""
    creator: str = ""
    license: str = ""
    license_version: str = ""
    license_url: str = ""
    source_url: str = ""
    provider: str = ""
    width: int = 0
    height: int = 0
    fallback: bool = False

    def credit_line(self) -> str:
        if self.fallback or not self.title:
            return ""
        who = self.creator or "Unknown"
        lic = (self.license or "").upper()
        if self.license_version:
            lic += " " + self.license_version
        return f"«{self.title}» — {who} — {lic} — {self.source_url}"


def _safe_name(query: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", query.lower()).strip("-")[:48] or "image"
    return f"{slug}_{hashlib.sha1(query.encode()).hexdigest()[:8]}"


def _validate(img_path: Path, min_w: int = 700, min_h: int = 500) -> tuple[int, int] | None:
    try:
        with Image.open(img_path) as im:
            im.verify()
        with Image.open(img_path) as im:
            w, h = im.size
            if w < min_w or h < min_h:
                return None
            return w, h
    except Exception:
        return None


def _ratio_ok(w: int, h: int, orientation: str) -> bool:
    if w <= 0 or h <= 0:
        return False
    r = w / h
    if orientation == "landscape":
        return r >= 1.25
    if orientation == "portrait":
        return r <= 0.86
    if orientation == "square":
        return 0.78 <= r <= 1.28
    return True


def _download(url: str, dest: Path, timeout: int = 35) -> bool:
    try:
        r = _SESSION.get(url, timeout=timeout, stream=True)
        if r.status_code != 200:
            return False
        dest.parent.mkdir(parents=True, exist_ok=True)
        tmp = dest.with_suffix(".part")
        with open(tmp, "wb") as f:
            for chunk in r.iter_content(65536):
                if chunk:
                    f.write(chunk)
        tmp.replace(dest)
        return True
    except Exception:
        return False


def _openverse_quota_ok() -> bool:
    """Anonymous Openverse search is limited per day; stop cleanly and fall back."""
    today = time.strftime("%Y-%m-%d")
    data = {}
    if SEARCH_DAY_FILE.exists():
        try:
            data = json.loads(SEARCH_DAY_FILE.read_text(encoding="utf8"))
        except Exception:
            data = {}
    if data.get("day") != today:
        data = {"day": today, "count": 0}
    if data.get("count", 0) >= SEARCH_DAY_LIMIT:
        return False
    data["count"] = data.get("count", 0) + 1
    SEARCH_DAY_FILE.parent.mkdir(parents=True, exist_ok=True)
    SEARCH_DAY_FILE.write_text(json.dumps(data), encoding="utf8")
    return True


def search_openverse(query: str, orientation: str = "landscape", per_page: int = 18) -> list[dict]:
    if not _openverse_quota_ok():
        return []
    params = {
        "q": query,
        "license_type": "commercial,modification",
        "page_size": min(20, max(3, per_page)),
        "mature": "false",
    }
    try:
        r = _SESSION.get("https://api.openverse.org/v1/images/", params=params, timeout=25)
        if r.status_code != 200:
            return []
        results = r.json().get("results", [])
    except Exception:
        return []
    out = []
    for it in results:
        lic = (it.get("license") or "").lower()
        if lic and lic not in ALLOWED_LICENSES:
            continue
        w, h = int(it.get("width") or 0), int(it.get("height") or 0)
        if not _ratio_ok(w, h, orientation):
            continue
        url = it.get("url") or ""
        if not url:
            continue
        out.append({
            "provider": "openverse",
            "url": url,
            "title": it.get("title") or query,
            "creator": it.get("creator") or "",
            "license": lic,
            "license_version": it.get("license_version") or "",
            "license_url": it.get("license_url") or "",
            "source_url": it.get("foreign_landing_url") or it.get("url") or "",
            "width": w, "height": h,
        })
    out.sort(key=lambda x: (LICENSE_RANK.get(x["license"], 9), -(min(x["width"], x["height"]))))
    return out


def search_unsplash(query: str, orientation: str = "landscape", per_page: int = 8) -> list[dict]:
    key = os.environ.get("UNSPLASH_ACCESS_KEY")
    if not key:
        return []
    try:
        r = _SESSION.get(
            "https://api.unsplash.com/search/photos",
            params={"query": query, "per_page": per_page, "orientation": orientation, "content_filter": "high"},
            headers={"Authorization": f"Client-ID {key}"},
            timeout=25,
        )
        if r.status_code != 200:
            return []
        out = []
        for it in r.json().get("results", []):
            w, h = int(it.get("width") or 0), int(it.get("height") or 0)
            if not _ratio_ok(w, h, orientation):
                continue
            raw = it.get("urls", {}).get("raw")
            if not raw:
                continue
            out.append({
                "provider": "unsplash",
                "url": raw + "&w=2200&q=88&fm=jpg&fit=max",
                "title": it.get("alt_description") or query,
                "creator": (it.get("user") or {}).get("name") or "",
                "license": "unsplash",
                "license_version": "",
                "license_url": "https://unsplash.com/license",
                "source_url": (it.get("links") or {}).get("html") or "",
                "width": w, "height": h,
            })
        return out
    except Exception:
        return []


def search_wikimedia(query: str, orientation: str = "landscape", limit: int = 8) -> list[dict]:
    """Two-step search (list=search then imageinfo); tolerant of busy search backends."""
    try:
        r = _SESSION.get(
            "https://commons.wikimedia.org/w/api.php",
            params={"action": "query", "list": "search", "srsearch": f"filetype:bitmap {query}", "srnamespace": 6,
                    "srlimit": limit, "format": "json"},
            timeout=25,
        )
        if r.status_code != 200:
            return []
        titles = [x["title"] for x in r.json().get("query", {}).get("search", [])]
        if not titles:
            return []
        r2 = _SESSION.get(
            "https://commons.wikimedia.org/w/api.php",
            params={"action": "query", "titles": "|".join(titles), "prop": "imageinfo",
                    "iiprop": "url|size|extmetadata", "iiurlwidth": 2200, "format": "json"},
            timeout=25,
        )
        if r2.status_code != 200:
            return []
        out = []
        for page in r2.json().get("query", {}).get("pages", {}).values():
            infos = page.get("imageinfo") or []
            if not infos:
                continue
            info = infos[0]
            w, h = int(info.get("width") or 0), int(info.get("height") or 0)
            if not _ratio_ok(w, h, orientation) or w < 900:
                continue
            md = info.get("extmetadata") or {}
            lic = (md.get("LicenseShortName", {}).get("value") or "").lower()
            if not any(k in lic for k in ("cc0", "public domain", "cc by")):
                continue
            if "nc" in lic or "nd" in lic:
                continue
            out.append({
                "provider": "wikimedia",
                "url": info.get("thumburl") or info.get("url"),
                "title": page.get("title", "").replace("File:", ""),
                "creator": re.sub("<[^>]+>", "", md.get("Artist", {}).get("value") or "")[:120],
                "license": lic,
                "license_version": "",
                "license_url": md.get("LicenseUrl", {}).get("value") or "",
                "source_url": info.get("descriptionurl") or "",
                "width": w, "height": h,
            })
        return out
    except Exception:
        return []


def fetch_photo(query: str, orientation: str = "landscape", cache_key: str | None = None,
                min_width: int = 900, allow_wikimedia: bool = True) -> Photo | None:
    """Search and download the best commercially usable photo for *query*.

    Returns a :class:`Photo` (cached on disk; cached copies skip network and quota).
    Returns ``None`` if nothing suitable is found; caller should use :mod:`art`.
    """
    cache_key = cache_key or _safe_name(query + "|" + orientation)
    dest = PHOTO_CACHE / f"{cache_key}.jpg"
    meta_path = PHOTO_CACHE / f"{cache_key}.json"
    if dest.exists() and meta_path.exists():
        try:
            meta = json.loads(meta_path.read_text(encoding="utf8"))
            if dest.stat().st_size > 20000:
                return Photo(path=str(dest), **meta)
        except Exception:
            pass
    candidates: list[dict] = []
    candidates += search_unsplash(query, orientation)
    candidates += search_openverse(query, orientation)
    if not candidates and allow_wikimedia:
        candidates += search_wikimedia(query, orientation)
    for cand in candidates:
        if cand["width"] and cand["width"] < min_width:
            continue
        if _download(cand["url"], dest):
            dims = _validate(dest)
            if dims:
                meta = {k: v for k, v in cand.items() if k not in ("url", "provider", "provider_meta")}
                meta["provider"] = cand["provider"]
                meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf8")
                return Photo(path=str(dest), width=dims[0], height=dims[1], **meta)
            try:
                dest.unlink(missing_ok=True)
            except Exception:
                pass
    return None


def duotone(path: str | Path, dark: str, light: str, strength: float = 0.88) -> Path:
    """Return a cached editorial duotone (dark→light) version of a photo.

    Tone mapping blends the original with a two-stop map so highlights/shadows stay
    legible; grain is added so the result reads as intentional print, not a filter.
    """
    import numpy as _np
    src = Path(path)
    dark = dark.lstrip("#")
    light = light.lstrip("#")
    key = hashlib.sha1(f"{src.resolve()}|{dark}|{light}|{strength}|{src.stat().st_mtime_ns}".encode()).hexdigest()[:10]
    out = PHOTO_CACHE / f"duo_{src.stem[:28]}_{key}.jpg"
    if out.exists() and out.stat().st_size > 5000:
        return out
    im = Image.open(src).convert("RGB")
    if max(im.size) > 2000:
        im.thumbnail((2000, 2000), Image.LANCZOS)
    arr = _np.asarray(im, dtype=_np.float32) / 255.0
    lum = 0.2126 * arr[..., 0] + 0.7152 * arr[..., 1] + 0.0722 * arr[..., 2]
    # gentle S-curve for editorial contrast
    l = _np.clip((lum - 0.04) / 0.92, 0, 1)
    l = l * l * (3 - 2 * l)
    d = _np.array([int(dark[i:i + 2], 16) for i in (0, 2, 4)], dtype=_np.float32) / 255.0
    h = _np.array([int(light[i:i + 2], 16) for i in (0, 2, 4)], dtype=_np.float32) / 255.0
    duo = d[None, None, :] * (1 - l[..., None]) + h[None, None, :] * l[..., None]
    outarr = arr * (1 - strength) + duo * strength
    rng = _np.random.default_rng(7)
    outarr = _np.clip(outarr + rng.normal(0, 0.018, outarr.shape[:2])[..., None], 0, 1)
    out.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray((outarr * 255).astype("uint8"), "RGB").save(out, quality=90, optimize=True)
    return out


if __name__ == "__main__":
    import sys
    q = " ".join(sys.argv[1:]) or "modern classroom students"
    p = fetch_photo(q)
    print(asdict(p) if p else "No photo found; use art fallback.")
