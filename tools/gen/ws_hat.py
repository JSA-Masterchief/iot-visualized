"""Raspberry Pi HAT builder for batch_waveshare_7.py (reuses the geometry helpers of batch_pihat_1.py). Not a batch file."""
from common import S, pin, part, emit
from batch_pihat_1 import HAT, PHAT, pin_xy, BT, COL0, PI4, PI_DS, HAT_MECH

WIKI = "https://www.waveshare.com/wiki/"
PI_SRC = S("Raspberry Pi 4 datasheet (40-pin header)", PI_DS, "physical pin numbers of the 40-pin header (GPIO to pin number)")


def hpin(pid, no, kind, text, name=None, tags=(), wire=True, **kw):
    return dict(d=pin(pid, name or pid, kind, text, [f"pin {no}", *tags], **kw), no=no, wire=wire)


def xpin(pid, kind, text, x, y, name=None, tags=(), **kw):
    """A pin that is not on the 40-pin header (screw terminal); placed at (x, y) on the board top."""
    return dict(d=pin(pid, name or pid, kind, text, list(tags), **kw), no=None, x=x, y=y, wire=False)


def hat(cid, doc, g, pins, body, parts, data, sketch_name, sketch, ext="py", size_note=""):
    HY = g["HY"]
    W, H = g["W"], g["H"]
    L = ['"""' + doc + ' Units: mm. Z up, board bottom at z=0, the 2 x 20 socket hangs under it.',
         f'Board {W} x {H} mm. The 2 x 20 socket is centred under the header, pin 1 top left, 2.54 mm pitch, the two rows 2.54 mm apart (the Pi header layout).',
         'Chip and connector bodies are simplified boxes placed by eye unless the note says otherwise."""',
         'import kit, fam', 'kit.start()', 'P = kit.palette()', f'BT = {BT}',
         f'fam.board({W}, {H}, BT, {g["colour"]}, {g["holes"]}, hole_r=1.375)',
         f'kit.box("socket", 50.8, 5.08, 8.5, 0.0, {HY}, -8.5, P["plastic"], 0.2)',
         'for _c in range(20):', '    for _r in (-1.27, 1.27):',
         f'        kit.box("socket_mouth", 1.5, 1.5, 0.06, {COL0} + _c * 2.54, {HY} + _r, -8.56, P["ic"])',
         f'        kit.box("socket_contact", 0.9, 0.9, 0.1, {COL0} + _c * 2.54, {HY} + _r, -8.6, P["gold"])']
    for no in range(1, 41):
        x, y = pin_xy(no, HY)
        L.append(f'kit.box("pad", 1.7, 1.7, 0.06, {x}, {y}, BT, P["gold"])')
    L += body
    for p in pins:
        if p["no"] is not None:
            x, y = pin_xy(p["no"], HY)
        else:
            x, y = p["x"], p["y"]
        L.append(f'kit.pin_anchor("{p["d"]["id"]}", {x}, {y}, BT + 1.2)')
    socket = part("socket", "2 x 20 socket", "A row of female sockets under the board. Each pin sits on the Pi header pin of the same number.")
    for pp, x, y, z in parts:
        L.append(f'kit.part_anchor("{pp["id"]}", {x}, {y}, {round(z, 2)})')
    L.append(f'kit.part_anchor("socket", 0.0, {HY}, -4.25)')
    L.append('kit.export()')
    d = dict(data)
    d["category"] = "module"
    d["pins"] = [p["d"] for p in pins]
    d["parts"] = [p for p, _x, _y, _z in parts] + [socket]
    d["wiring"] = [{"pin": p["d"]["id"], "to": f"{PI4}:P{p['no']}"} for p in pins if p["wire"] and p["no"] is not None]
    d["model_notes"] = d.get("model_notes", "") + (" " + size_note if size_note else "")
    emit(cid, "\n".join(L) + "\n", d, sketch_name, sketch, ext=ext)
