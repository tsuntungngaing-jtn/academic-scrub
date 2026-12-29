"""Offline inventory of figure containers and image dimensions, not provenance."""

import argparse
import json
import math
import re
import struct
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path


OFFICE = {".docx": "word/", ".pptx": "ppt/", ".xlsx": "xl/"}
PICTURES = {".png", ".jpg", ".jpeg", ".gif", ".tif", ".tiff", ".bmp",
            ".wmf", ".emf", ".svg", ".webp", ".jxr", ".wdp", ".ico"}
XML_LIMIT = 64 * 1024 * 1024


def local_name(tag):
    return tag.rsplit("}", 1)[-1]


def read_xml(stream):
    data = stream.read(XML_LIMIT + 1)
    if len(data) > XML_LIMIT:
        raise ValueError("XML part exceeds the 64 MiB inspection limit")
    if b"<!ENTITY" in data.replace(b"\x00", b""):
        raise ValueError("XML entity declarations are unsupported")
    return ET.fromstring(data)


def office(path, prefix):
    """Count stored objects, including headers and notes. Do not resolve targets."""
    counts = dict(native_tables=0, chart_parts=0, media_images=0, external_relationships=0)
    with zipfile.ZipFile(path) as package:
        for item in package.infolist():
            name = item.filename
            if name.startswith(prefix + "media/") and Path(name).suffix.lower() in PICTURES:
                counts["media_images"] += 1
                continue
            rels = name.endswith(".rels")
            if not rels and not (name.startswith(prefix) and name.endswith(".xml")):
                continue
            # Avoid parsing raw cells, string caches or unrelated workbook metadata.
            if prefix == "xl/" and not rels and not name.startswith(("xl/tables/", "xl/charts/")):
                continue
            with package.open(item) as stream:
                root = read_xml(stream)
            if rels:
                counts["external_relationships"] += sum(
                    local_name(el.tag) == "Relationship" and
                    el.get("TargetMode", "").lower() == "external" for el in root
                )
            elif local_name(root.tag) == "chartSpace":
                counts["chart_parts"] += 1
            elif prefix == "xl/":
                counts["native_tables"] += int(local_name(root.tag) == "table")
            else:
                counts["native_tables"] += sum(local_name(el.tag) == "tbl" for el in root.iter())
    return counts


def svg(path):
    with path.open("rb") as stream:
        root = read_xml(stream)
    if local_name(root.tag) != "svg":
        raise ValueError("Expected an SVG root element")
    counts = dict(text_elements=0, image_elements=0, embedded_rasters=0, external_hrefs=0)
    for el in root.iter():
        name = local_name(el.tag)
        href = el.get("href", el.get("{http://www.w3.org/1999/xlink}href", "")).strip().lower()
        if href and not href.startswith(("#", "data:")):
            counts["external_hrefs"] += 1
        if name == "text":
            counts["text_elements"] += 1
        if name == "image":
            counts["image_elements"] += 1
            if re.match(r"data:image/(?:png|jpe?g|gif|tiff?|bmp|webp|avif)(?:;|,)", href):
                counts["embedded_rasters"] += 1
    return counts


def jpeg_dimensions(stream):
    """Read the first SOF dimensions, skipping comments and EXIF thumbnails."""
    if stream.read(2) != b"\xff\xd8":
        raise ValueError("Bad JPEG signature")
    while stream.read(1) == b"\xff":
        marker = stream.read(1)
        while marker == b"\xff":
            marker = stream.read(1)
        if not marker or marker in (b"\xd9", b"\xda"):
            break
        code = marker[0]
        if code == 1 or 0xD0 <= code <= 0xD8:
            continue
        length = int.from_bytes(stream.read(2), "big")
        if length < 2:
            break
        if 0xC0 <= code <= 0xCF and code not in (0xC4, 0xC8, 0xCC):
            if length < 8:
                break
            height, width = struct.unpack(">xHH", stream.read(5))
            return width, height
        stream.seek(length - 2, 1)
    raise ValueError("Missing JPEG frame dimensions")


def inspect(path, width_mm=None):
    suffix = path.suffix.lower()
    if suffix in OFFICE:
        return office(path, OFFICE[suffix])
    if suffix == ".svg":
        return svg(path)
    if suffix not in (".png", ".jpg", ".jpeg"):
        raise ValueError("Supported: DOCX, PPTX, XLSX, SVG, PNG, JPG, JPEG")
    with path.open("rb") as stream:
        if suffix == ".png":
            if stream.read(16) != b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR":
                raise ValueError("Bad PNG header")
            width, height = struct.unpack(">II", stream.read(8))
        else:
            width, height = jpeg_dimensions(stream)
    if not width or not height:
        raise ValueError("Invalid image dimensions")
    result = dict(width_px=width, height_px=height)
    if width_mm is not None:
        result.update(width_mm=width_mm, effective_dpi=round(width * 25.4 / width_mm, 2))
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", metavar="FILE", nargs="+", type=Path)
    parser.add_argument("--width-mm", type=float, help="Placed width of standalone PNG/JPEG files")
    parser.add_argument("--json", action="store_true", help="Print a JSON array")
    args = parser.parse_args(argv)
    if args.width_mm is not None and not (0 < args.width_mm < math.inf):
        parser.error("--width-mm must be positive and finite")
    results = []
    for path in args.files:
        try:
            fields = inspect(path, args.width_mm)
        except (ValueError, OSError, RuntimeError, zipfile.BadZipFile, ET.ParseError, struct.error) as exc:
            fields = {"error": str(exc)}
        results.append({"file": str(path), **fields})
        if not args.json:
            print(path, " ".join(f"{key}={value}" for key, value in fields.items()))
    if args.json:
        print(json.dumps(results, allow_nan=False, indent=2))
    else:
        print("Counts and image headers only. Source, content and visual quality are unverified.")
    return int(any("error" in result for result in results))


if __name__ == "__main__":
    sys.exit(main())
