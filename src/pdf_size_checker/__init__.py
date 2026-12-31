"""Check if a PDF fits an upload limit. Reads the file locally, no network calls."""
import math
import os
import re
import zlib

__version__ = "1.0.0"
COMPRESS_URL = "https://zerocloudpdf.com/compress-pdf"
_UNITS = {"b": 1, "kb": 1024, "mb": 1024 * 1024}
_OBJSTM = re.compile(
    rb"<<((?:(?!stream)[\s\S]){0,2000}?/Type\s*/ObjStm(?:(?!stream)[\s\S]){0,2000}?)>>\s*stream\r?\n"
)
_DICT = re.compile(rb"<<(?:[^<>]|<<[^<>]*>>|<[0-9A-Fa-f\s]*>)*>>")
_MAX_INFLATE = 64 * 1024 * 1024


def parse_size(text):
    """Turn "200kb", "1.5 MB" or "2mb" into bytes. 1 KB = 1024 bytes."""
    m = re.fullmatch(r"\s*([0-9]+(?:\.[0-9]+)?)\s*(b|kb|mb)\s*", str(text), re.I)
    if not m:
        return None
    size = math.floor(float(m.group(1)) * _UNITS[m.group(2).lower()])
    return size if size > 0 else None


def format_size(size):
    if size < 1024:
        return f"{size} bytes"
    if size < 1024 * 1024:
        return f"{size / 1024:.1f} KB"
    return f"{size / (1024 * 1024):.2f} MB"


def count_pages(data):
    """Best effort page count, or None when it is not clear. It never guesses."""
    if re.search(rb"/Encrypt\s+\d+\s+\d+\s+R", data):
        return None
    parts = [data]
    for m in _OBJSTM.finditer(data):
        end = data.find(b"endstream", m.end())
        if end < 0:
            break
        try:
            parts.append(zlib.decompressobj().decompress(data[m.end():end], _MAX_INFLATE))
        except zlib.error:
            pass  # unreadable stream: leave it out
    best = 0
    for m in _DICT.finditer(b"\n".join(parts)):
        if re.search(rb"/Type\s*/Pages\b", m.group(0)):
            c = re.search(rb"/Count\s+(\d+)", m.group(0))
            if c:
                best = max(best, int(c.group(1)))
    return best or None


def check_pdf(path, target):
    limit = parse_size(target)
    if limit is None:
        raise ValueError(
            f'Could not read the target size "{target}". '
            "Try 100kb, 200kb, 1mb, 2mb, 5mb or your own, like 350kb."
        )
    try:
        with open(path, "rb") as f:
            data = f.read()
    except OSError:
        raise ValueError(f"Could not open the file: {path}") from None
    name = os.path.basename(path)
    if b"%PDF-" not in data[:1024]:
        raise ValueError(f"This does not look like a PDF: {name}")
    return {
        "file": name,
        "bytes": len(data),
        "limit": limit,
        "fits": len(data) <= limit,
        "pages": count_pages(data),
        "compressUrl": COMPRESS_URL,
    }
