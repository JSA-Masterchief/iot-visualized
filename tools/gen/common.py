"""Helpers for the batch generators in tools/gen/: each batch file describes parts as data and
calls emit() to write components/<id>/{build.py, component.json, code/<sketch>/<sketch>.ino}."""
import json
import os
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
COMP = ROOT / "components"
KICAD = "https://gitlab.com/kicad/libraries/kicad-footprints/-/raw/master/"
UNO = "arduino-uno-r3"


def S(label, url, used):
    return dict(label=label, url=url, used_for=used)


def pin(pid, name, kind, text, tags=(), **kw):
    d = dict(id=pid, name=name, kind=kind, text=text, tags=list(tags))
    d.update(kw)
    return d


def part(pid, name, text):
    return dict(id=pid, name=name, text=text)


def kicad(path, used):
    return S(f"KiCad footprint {Path(path).stem}", KICAD + path, used)


def emit(cid, build, data, sketch_name, sketch, ext="ino"):
    d = COMP / cid
    (d / "code" / sketch_name).mkdir(parents=True, exist_ok=True)
    (d / "build.py").write_text(textwrap.dedent(build).lstrip(), encoding="utf-8")
    data = dict(id=cid, **data)
    data.setdefault("code", {})
    data["code"]["file"] = f"code/{sketch_name}/{sketch_name}.{ext}"
    (d / "component.json").write_text(json.dumps(data, indent=1, ensure_ascii=False), encoding="utf-8")
    (d / "code" / sketch_name / f"{sketch_name}.{ext}").write_text(textwrap.dedent(sketch).lstrip(), encoding="utf-8")
    import sys
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import w1_review                      # board model fixes from the W1 review; no-op for every other id
    w1_review.apply(cid)


def dip_build(doc, pins, label, sub="", wide=False):
    return f'''
    """{doc} Units: mm. Package geometry: KiCad Package_DIP (2.54 mm pitch, rows {15.24 if wide else 7.62} mm apart)."""
    import kit, fam
    kit.start()
    fam.dip({pins!r}, {label!r}, {sub!r}, wide={wide})
    kit.export()
    '''


def dip_parts(inside):
    return [part("die", "Silicon die", inside),
            part("notch", "Pin 1 notch", "The half-moon notch marks the top. Pin 1 is just left of it (with the dot), and pins count down that side, then back up the other.")]
