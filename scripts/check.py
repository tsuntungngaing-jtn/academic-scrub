"""Read-only bilingual editorial cues. A hit is a location to review, never a deletion."""
import argparse
import csv
import json
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path


rules = {
    "过程": (
        r"作业|老师|评分|得分|考核标准|课程设计|课程报告|题目要求|按[^。！？]{0,5}要求|附件|"
        r"提示词|本次任务|可直接提交|已为您|上一轮|最终版|待补|根据您|满足题目|"
        r"根据(?:用户|老师|题目|课程|助教)的?|提交前|本次修改|修订稿|请在此填写|"
        r"\b(?:assignments?|homework|coursework|grading criteria|marking scheme|rubrics?|"
        r"as (?:you )?requested|as per (?:your|the) (?:instructions?|request)|"
        r"deliverables?|(?:provided|attached|uploaded) (?:files?|materials?|documents?)|"
        r"your prompt|previous draft|ready (?:for submission|to submit)|"
        r"(?:author|editor) check|insert (?:figure|table) here|TODO|TBD)\b"
    ),
    "辩解": (
        r"值得(?:特别)?(?:注意|强调)|需要(?:特别)?(?:指出|说明|强调)|仅供参考|不能据此|"
        r"不意味着|并非|而非|并不代表|绝不|旨在说明|无意(?:暗示|声称|证明)|"
        r"(?:可能|或许|也许|似乎|在一定程度上)(?:会|仅|仍|还|也|，|\s)*"
        r"(?:可能|或许|也许|似乎|在一定程度上)|"
        r"\b(?:we (?:do not|cannot) claim|should be (?:noted|emphasi[sz]ed)|"
        r"it is (?:important|worth|necessary) to (?:note|stress|emphasi[sz]e)|"
        r"(?:may|might|could|possibly|potentially|perhaps)\s+(?:also\s+)?"
        r"(?:may|might|could|possibly|potentially|perhaps)|does not imply|"
        r"(?:is|are) not intended to (?:claim|imply|suggest|prove))\b"
    ),
    "空评": (
        r"充分体现|有力支撑|意义重大|显著提升|赋能|综上所述|具有重要意义|充分彰显|"
        r"\b(?:delve into|pivotal|underscores|groundbreaking|game.changing|"
        r"remarkable breakthrough|plays? a crucial role)\b"
    ),
}


def local(tag):
    return tag.rsplit("}", 1)[-1]


def xml(stream):
    data = stream.read(64 * 1024 * 1024 + 1)
    if len(data) > 64 * 1024 * 1024:
        raise ValueError("XML part exceeds 64 MiB")
    if b"<!ENTITY" in data.replace(b"\0", b""):
        raise ValueError("XML entity declarations are unsupported")
    return ET.fromstring(data)


def visible(node):
    """Join split text runs while skipping math, field instructions and phonetic runs."""
    if local(node.tag) in {"oMath", "oMathPara", "instrText", "f", "rPh", "del", "delText"}:
        return ""
    if local(node.tag) in {"tab", "br", "cr"}:
        return " "
    return (node.text or "") + "".join(visible(child) for child in node if local(child.tag) != "p")


def cells(root, name, strings, used):
    for i, cell in enumerate(root.iter(), 1):
        if local(cell.tag) != "c":
            continue
        kind = cell.get("t")
        if kind not in {"s", "str", "inlineStr"}:
            continue
        tag = "is" if kind == "inlineStr" else "v"
        value = next((visible(el) for el in cell if local(el.tag) == tag), "")
        if kind == "s":
            if not value.isdigit() or int(value) >= len(strings):
                raise ValueError(f"Invalid shared string index in {name}")
            used.add(int(value))
            value = strings[int(value)]
        yield f"{name}@{cell.get('r', i)}", value


def office(path):
    with zipfile.ZipFile(path) as archive:
        strings, used = [], set()
        shared = "xl/sharedStrings.xml"
        if shared in archive.namelist():
            with archive.open(shared) as stream:
                strings = [visible(el) for el in xml(stream) if local(el.tag) == "si"]
        for name in archive.namelist():
            if name == shared or not name.endswith(".xml"):
                continue
            if not name.startswith(("word/", "ppt/", "xl/", "docProps/")):
                continue
            with archive.open(name) as stream:
                root = xml(stream)
            if name.startswith("xl/worksheets/"):
                yield from cells(root, name, strings, used)
                continue
            chart = "/charts/" in name
            for i, node in enumerate(root.iter(), 1):
                tag = local(node.tag)
                loc = f"{name}@{i}"
                if tag == "p" or (name.startswith("docProps/") and not len(node)):
                    yield loc, visible(node)
                elif chart and tag == "v":
                    # Includes series names, category labels and cached chart titles.
                    yield loc, node.text or ""
                elif name.startswith("xl/comments") and tag == "text":
                    yield loc, visible(node)
                for key, value in node.attrib.items():
                    if local(key) in {"descr", "title", "name"}:
                        yield loc, value
        for index, value in enumerate(strings):
            if index not in used:
                yield f"{shared}@unreferenced[{index}]", value


def prose(lines):
    """Skip common fenced code, literal LaTeX and math blocks, preserving line numbers."""
    close = None
    for number, line in enumerate(lines, 1):
        stripped = line.strip()
        if close is not None:
            if close in stripped:
                close = None
            continue
        fence = re.match(r"(```+|~~~+)", stripped)
        env = re.search(r"\\begin\{((?:verbatim|lstlisting|minted|equation|align|gather)\*?)\}", line)
        if fence or env:
            end = fence.group(1) if fence else r"\end{" + env.group(1) + "}"
            if end not in line[(fence or env).end():]:
                close = end
            continue
        if stripped in ("$$", r"\["):
            close = "$$" if stripped == "$$" else r"\]"
            continue
        line = re.sub(r"`[^`]*`|\$\$.*?\$\$|\$[^$]+\$|\\\(.*?\\\)|\\\[.*?\\\]", " ", line)
        yield number, line


def parts(path):
    path = Path(path)
    ext = path.suffix.lower()
    if ext in (".docx", ".pptx", ".xlsx"):
        yield from office(path)
    elif ext == ".svg":
        with path.open("rb") as stream:
            root = xml(stream)
        for i, node in enumerate(root.iter(), 1):
            if local(node.tag) in ("text", "title", "desc"):
                yield i, "".join(node.itertext())
    elif ext == ".csv":
        with path.open(encoding="utf-8-sig", newline="") as stream:
            reader = csv.reader(stream)
            for row in reader:
                for cell in row:
                    if not cell.lstrip().startswith("="):
                        yield reader.line_num, cell
    elif ext in (".txt", ".md", ".tex"):
        lines = path.read_text(encoding="utf-8-sig").splitlines()
        yield from enumerate(lines, 1) if ext == ".txt" else prose(lines)
    else:
        raise ValueError("Unsupported format: " + ext)


def scan(path):
    for loc, text in parts(path):
        for kind, pattern in rules.items():
            for match in re.finditer(pattern, text, re.I):
                yield loc, kind, match.group(), text[max(0, match.start() - 25):match.end() + 25]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", metavar="FILE")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args(argv)
    results = []
    for arg in args.files:
        report = {"file": arg}
        try:
            hits = list(scan(Path(arg)))
            if args.json:
                report["hits"] = [dict(zip(("location", "kind", "term", "snippet"), h)) for h in hits]
            else:
                print(arg, len(hits), "candidates, manual review required")
                for hit in hits:
                    print(*hit, sep=" | ")
        except (OSError, RuntimeError, ValueError, zipfile.BadZipFile, ET.ParseError) as exc:
            report["error"] = str(exc)
            if not args.json:
                print(arg, str(exc), file=sys.stderr)
        results.append(report)
    if args.json:
        print(json.dumps(results, indent=2))
    return int(any("error" in row for row in results))


if __name__ == "__main__":
    sys.exit(main())
