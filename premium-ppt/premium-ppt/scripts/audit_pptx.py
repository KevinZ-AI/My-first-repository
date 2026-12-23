#!/usr/bin/env python3
"""Static, read-only PPTX lint. Findings require human review; not a renderer."""
from __future__ import annotations

import argparse
import posixpath
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import BadZipFile, ZipFile

NS = {
    "p": "http://schemas.openxmlformats.org/presentationml/2006/main",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "c": "http://schemas.openxmlformats.org/drawingml/2006/chart",
}
REL = "http://schemas.openxmlformats.org/package/2006/relationships"
EMU_PER_INCH = 914400
PLACEHOLDER = re.compile(
    r"(?i)^(?:\s*(?:lorem ipsum\b.*|TODO\b.*|TBD|\[insert[^\]]*\]|\[placeholder\]|"
    r"click to add (?:title|text|subtitle)|单击此处添加(?:标题|文本|副标题)|"
    r"在此处添加(?:标题|文本)|\[待补充\])\s*)$"
)


def local_name(tag):
    return tag.rsplit("}", 1)[-1]


def slide_target(target):
    if target.startswith("/"):
        return target.lstrip("/")
    return posixpath.normpath(posixpath.join("ppt", target))


def get_transform(shape):
    for q in ("p:spPr/a:xfrm", "p:xfrm"):
        el = shape.find(q, NS)
        if el is not None:
            return el
    return None


def shape_name(shape):
    for node in shape.iter():
        if local_name(node.tag) == "cNvPr":
            return node.get("name", "(unnamed)")
    return "(unnamed)"


def audit(path, expected_slides=None):
    errors, warnings, details = [], [], []
    try:
        with ZipFile(path) as z:
            broken = z.testzip()
            if broken:
                return [f"Broken ZIP entry: {broken}"], warnings, details
            members = set(z.namelist())
            # Check XML syntax; do not claim to validate the entire OOXML schema.
            for name in sorted(members):
                if name.endswith((".xml", ".rels")):
                    try:
                        ET.fromstring(z.read(name))
                    except ET.ParseError as exc:
                        errors.append(f"Invalid XML {name}: {exc}")
            if errors:
                return errors, warnings, details
            essentials = [
                "[Content_Types].xml", "_rels/.rels", "ppt/presentation.xml",
                "ppt/_rels/presentation.xml.rels",
            ]
            missing = [m for m in essentials if m not in members]
            if missing:
                return [f"Missing required package entries: {missing}"], warnings, details
            pres = ET.fromstring(z.read("ppt/presentation.xml"))
            prs_rels = ET.fromstring(z.read("ppt/_rels/presentation.xml.rels"))
            mapping = {
                e.get("Id"): e.get("Target")
                for e in prs_rels.findall(f"{{{REL}}}Relationship")
                if e.get("Type", "").endswith("/slide") and e.get("Target")
                and e.get("TargetMode") != "External"
            }
            slide_ids = pres.findall("p:sldIdLst/p:sldId", NS)
            count = len(slide_ids)
            if count == 0:
                errors.append("No slides in presentation order.")
            if expected_slides is not None and count != expected_slides:
                errors.append(f"Expected {expected_slides} slides; found {count}.")
            size = pres.find("p:sldSz", NS)
            if size is None:
                errors.append("Missing slide size.")
                return errors, warnings, details
            try:
                sw, sh = int(size.get("cx", "0")), int(size.get("cy", "0"))
            except ValueError:
                sw = sh = 0
            if sw <= 0 or sh <= 0:
                errors.append("Invalid slide size.")
                return errors, warnings, details
            details.append(f"Slides: {count}; canvas {sw/EMU_PER_INCH:.2f} x {sh/EMU_PER_INCH:.2f} in")
            tolerance = int(0.025 * EMU_PER_INCH)
            for index, sldid in enumerate(slide_ids, 1):
                rid = sldid.get(f"{{{NS['r']}}}id")
                target = mapping.get(rid)
                if not target or slide_target(target) not in members:
                    errors.append(f"Slide {index}: missing slide relationship or target ({rid}).")
                    continue
                slide = ET.fromstring(z.read(slide_target(target)))
                sp_tree = slide.find("p:cSld/p:spTree", NS)
                if sp_tree is None:
                    errors.append(f"Slide {index}: missing shape tree.")
                    continue
                text_boxes = len(slide.findall(".//p:txBody", NS))
                charts = len(slide.findall(".//c:chart", NS))
                tables = len(slide.findall(".//a:tbl", NS))
                pictures = len(slide.findall(".//p:pic", NS))
                group_count = len(slide.findall(".//p:grpSp", NS))
                details.append(
                    f"Slide {index}: text bodies={text_boxes}, charts={charts}, "
                    f"tables={tables}, pictures={pictures}, groups={group_count}"
                )
                for para in slide.findall(".//a:p", NS):
                    line = "".join(t.text or "" for t in para.findall(".//a:t", NS))
                    if PLACEHOLDER.fullmatch(line):
                        warnings.append(f"Slide {index}: possible residual placeholder {line[:120]!r}")
                # Check only unrotated top-level objects; do not misinterpret group coordinates.
                for shape in sp_tree:
                    if local_name(shape.tag) not in {"sp", "pic", "graphicFrame", "cxnSp"}:
                        continue
                    xfrm = get_transform(shape)
                    if xfrm is None or xfrm.get("rot", "0") not in {"0", ""}:
                        continue
                    off, ext = xfrm.find("a:off", NS), xfrm.find("a:ext", NS)
                    if off is None or ext is None:
                        continue
                    try:
                        x, y = int(off.get("x")), int(off.get("y"))
                        w, h = int(ext.get("cx")), int(ext.get("cy"))
                    except (TypeError, ValueError):
                        warnings.append(f"Slide {index}: invalid transform in {shape_name(shape)!r}")
                        continue
                    if w < 0 or h < 0:
                        warnings.append(f"Slide {index}: negative extent in {shape_name(shape)!r}")
                    if x < -tolerance or y < -tolerance or x + w > sw + tolerance or y + h > sh + tolerance:
                        warnings.append(f"Slide {index}: potential out-of-bounds object {shape_name(shape)!r}; inspect bleed/crop/intent.")
    except (BadZipFile, OSError, ET.ParseError, RuntimeError, NotImplementedError) as exc:
        errors.append(f"Cannot read PPTX safely: {exc}")
    return errors, warnings, details


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pptx", type=Path)
    parser.add_argument("--expected-slides", type=int)
    args = parser.parse_args()
    if args.expected_slides is not None and args.expected_slides < 1:
        parser.error("--expected-slides must be positive")
    errors, warnings, details = audit(args.pptx, args.expected_slides)
    for line in details:
        print(line)
    for line in errors:
        print(f"ERROR: {line}")
    for line in warnings:
        print(f"REVIEW: {line}")
    print(f"Static check: {len(errors)} errors; {len(warnings)} review findings.")
    print("LIMITS: no schema-completeness, actual rendering, overlap, font, factual or editability guarantee; grouped/rotated geometry skipped. Inspect final slides separately.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
