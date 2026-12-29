"""Measure PDF objects in physical page order. Requires optional PyMuPDF.

Coordinates are in points from the displayed page's top-left. The first and
last span boxes are examples in extraction order. Object bounds and colours
precede clipping and compositing. No OCR or inferred typography.
"""

import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys

try:
    import pymupdf
except ImportError:
    pymupdf = None


def page_numbers(spec, total):
    if spec is None:
        return range(1, total + 1)
    selected = set()
    for token in spec.split(","):
        match = re.fullmatch(r"([1-9][0-9]{0,8})(?:-([1-9][0-9]{0,8}))?", token.strip())
        if not match:
            raise ValueError("Invalid physical page selection")
        start, end = int(match[1]), int(match[2] or match[1])
        if start > end or end > total:
            raise ValueError("Page range outside the PDF")
        selected.update(range(start, end + 1))
    return sorted(selected)


def font_name(name):
    return re.sub(r"^[A-Z]{6}\+", "", name)


def rgb(colour):
    if colour is None:
        return None
    if len(colour) == 1:
        colour = colour * 3
    if len(colour) != 3:
        return None
    return "#" + "".join(f"{round(255 * max(0, min(channel, 1))):02X}" for channel in colour)


def measure_page(page):
    matrix = page.rotation_matrix

    def box(bounds):
        return [round(v, 2) for v in pymupdf.Rect(bounds) * matrix]

    groups = {}
    flags = pymupdf.TEXTFLAGS_DICT & ~pymupdf.TEXT_PRESERVE_IMAGES
    for block in page.get_text("dict", flags=flags)["blocks"]:
        for line in block.get("lines", ()):
            for span in line["spans"]:
                # Newer engines expose invisible text, e.g. a hidden OCR layer.
                if span.get("alpha") == 0 or not span["text"].strip():
                    continue
                name = font_name(span["font"])
                size = round(span["size"], 2)
                colour = f'#{span["color"]:06X}'
                bounds = box(span["bbox"])
                key = name, size, colour, span.get("alpha")
                if key not in groups:
                    groups[key] = dict(font=name, size_pt=size, color=colour,
                                       alpha=span.get("alpha"), spans=0, characters=0,
                                       first_bbox_pt=bounds)
                group = groups[key]
                group["spans"] += 1
                group["characters"] += len(span["text"])
                group["last_bbox_pt"] = bounds

    vectors = Counter()
    for path in page.get_drawings():
        width = path.get("width")
        key = (round(width, 3) if width is not None else None,
               rgb(path.get("color")), rgb(path.get("fill")))
        vectors[key] += 1
    styles = [dict(width_pt=w, stroke=stroke, fill=fill, paths=count)
              for (w, stroke, fill), count in vectors.most_common()]
    images = []
    for item in page.get_image_info():
        # An object may lie entirely outside the page. Intersection alone
        # cannot establish visibility through clipping paths and overlays.
        bounds = pymupdf.Rect(item["bbox"]) * matrix
        images.append(dict(width_px=item["width"], height_px=item["height"],
                           bbox_pt=box(item["bbox"]),
                           intersects_page=page.rect.intersects(bounds)))
    return dict(page=page.number + 1, width_pt=round(page.rect.width, 2),
                height_pt=round(page.rect.height, 2), rotation_deg=page.rotation,
                text_styles=sorted(groups.values(), key=lambda s: -s["characters"]),
                vector_styles=styles, images=images)


def measure(path, selection=None):
    data = path.read_bytes()
    with pymupdf.open(stream=data, filetype="pdf") as doc:
        if not doc.is_pdf or doc.needs_pass or not len(doc):
            raise ValueError("An unlocked PDF with pages is required")
        pages = page_numbers(selection, len(doc))
        return dict(sha256=hashlib.sha256(data).hexdigest(), page_count=len(doc),
                    pymupdf_version=pymupdf.VersionBind,
                    pages=[measure_page(doc[n - 1]) for n in pages])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--pages", help="1-based physical pages, e.g. 1,3-4. Default: all.")
    parser.add_argument("--output", type=Path, help="New JSON file. Default: stdout.")
    args = parser.parse_args(argv)
    if pymupdf is None:
        print("PDF measurement requires PyMuPDF (python -m pip install pymupdf).", file=sys.stderr)
        return 1
    # Parser diagnostics can contain private file names. Emit only fixed messages.
    utils = pymupdf.TOOLS
    errors, warnings = utils.mupdf_display_errors(), utils.mupdf_display_warnings()
    try:
        utils.mupdf_display_errors(False)
        utils.mupdf_display_warnings(False)
        data = json.dumps(measure(args.file, args.pages), allow_nan=False, indent=2)
    except Exception:
        print("Cannot measure PDF. Check the file, permissions and page range.", file=sys.stderr)
        return 1
    finally:
        utils.mupdf_display_errors(errors)
        utils.mupdf_display_warnings(warnings)
    if args.output is None:
        print(data)
    else:
        try:
            # Exclusive creation also protects the PDF through a link or alias.
            with args.output.open("x", encoding="utf-8") as stream:
                stream.write(data + "\n")
        except OSError:
            print("Cannot create output. Choose a new writable file.", file=sys.stderr)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
