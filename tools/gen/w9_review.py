"""W9 model review (second pass), applied by w1_review.apply() which common.emit() calls after a generator wrote a part.

Same convention as w1_review: every fix lives here (or in the part's own generator) so that regenerating a batch
reproduces it. Each fix replaces exact generator output text, skips quietly when already applied (marker comment
"# W9") and appends a "[W9 review]" sentence to model_notes.
"""
import json
from pathlib import Path

R = Path(__file__).resolve().parent.parent.parent / "components"


def _notes(cid, text):
    cj = R / cid / "component.json"
    d = json.loads(cj.read_text(encoding="utf-8"))
    d["model_notes"] = d["model_notes"].rstrip() + " [W9 review] " + text
    cj.write_text(json.dumps(d, indent=1, ensure_ascii=False), encoding="utf-8")


def patch(cid, subs, note, append=""):
    """subs: list of (old, new) exact replacements in build.py; append: code inserted before kit.export()."""
    p = R / cid / "build.py"
    t = p.read_text(encoding="utf-8")
    if "# W9" in t:
        return
    for old, new in subs:
        assert old in t, (cid, old)
        t = t.replace(old, new)
    if append:
        i = t.rindex("kit.export()")
        t = t[:i] + "# W9 review additions\n" + append + t[i:]
    else:
        t = t.replace("kit.export()", "# W9 review applied\nkit.export()", 1) if "# W9" not in t else t
    p.write_text(t, encoding="utf-8")
    _notes(cid, note)


FIXES = {}


def fix(cid):
    def deco(f):
        FIXES[cid] = f
        return f
    return deco


# ------------------------------------------------------------------ Unexpected Maker
@fix("um-feathers3")
def _feathers3(cid):
    patch(cid, [
        ('kit.box("rst_btn", 2.2, 2.2, 1.4, -5.0, 6.5, BT, P["steel"], 0.2)', 'kit.box("rst_btn", 3.6, 3.0, 1.6, -5.7, 6.2, BT, P["steel"], 0.15)\nkit.cyl("rst_cap", 0.95, 0.5, -5.7, 6.2, BT + 1.6, P["ic"], 16)'),
        ('kit.box("boot_btn", 2.2, 2.2, 1.4, -4.4, -1.9, BT, P["steel"], 0.2)', 'kit.box("boot_btn", 3.6, 3.0, 1.6, -5.7, -1.8, BT, P["steel"], 0.15)\nkit.cyl("boot_cap", 0.95, 0.5, -5.7, -1.8, BT + 1.6, P["ic"], 16)'),
        ('kit.box("rgb_led", 1.2, 1.2, 0.6, -3.6, -12.0, BT, P["white"], 0.1)', 'kit.box("rgb_led", 1.2, 1.2, 0.6, -5.3, -12.2, BT, P["white"], 0.1)'),
        ('kit.part_anchor("rst", -5.0, 6.5, BT + 2.0)', 'kit.part_anchor("rst", -5.7, 6.2, BT + 2.6)'),
        ('kit.part_anchor("boot", -4.4, -1.9, BT + 2.0)', 'kit.part_anchor("boot", -5.7, -1.8, BT + 2.6)'),
        ('kit.part_anchor("rgb", -3.6, -12.0, BT + 1.4)', 'kit.part_anchor("rgb", -5.3, -12.2, BT + 1.4)'),
    ], "The RST and BOOT buttons (3.6 x 3.0 mm, silver with a black cap), the RGB LED, the 2-pin LiPo connector at the right edge and the STEMMA QT connector at the bottom edge "
       "were placed again by measuring the FeatherS3 pinout card (the card's own scale: 15.7 px per mm from the 2.54 mm pad pitch), good to about 0.5 mm; the connector bodies "
       "(8 x 8 x 6 mm LiPo, 6.2 x 4.2 x 3 mm STEMMA QT) and button heights are typical values, not from a drawing.",
    append='''kit.box("lipo_jst", 8.0, 8.0, 6.0, 7.0, 12.4, BT, P["plastic"], 0.15)     # 2-pin LiPo connector, card position
kit.box("stemma_qt", 6.2, 4.2, 3.0, 3.9, -24.2, BT, P["plastic"], 0.15)    # STEMMA QT (JST SH), bottom edge
''')


@fix("um-pros3")
def _pros3(cid):
    patch(cid, [
        ('kit.box("usb_c", 9.0, 7.5, 3.2, 0.0, 22.5, BT, P["steel"], 0.8)', 'kit.box("usb_c", 9.0, 7.5, 3.2, 0.0, 21.5, BT, P["steel"], 0.8)'),
        ('kit.box("rst_btn", 2.2, 2.2, 1.4, -3.9, -1.4, BT, P["steel"], 0.2)', 'kit.box("rst_btn", 3.6, 3.0, 1.6, -3.7, -1.3, BT, P["steel"], 0.15)\nkit.cyl("rst_cap", 0.95, 0.5, -3.7, -1.3, BT + 1.6, P["ic"], 16)'),
        ('kit.box("boot_btn", 2.2, 2.2, 1.4, -3.9, -8.9, BT, P["steel"], 0.2)', 'kit.box("boot_btn", 3.6, 3.0, 1.6, -3.7, -9.1, BT, P["steel"], 0.15)\nkit.cyl("boot_cap", 0.95, 0.5, -3.7, -9.1, BT + 1.6, P["ic"], 16)'),
        ('kit.box("rgb_led", 1.2, 1.2, 0.6, -5.5, -21.7, BT, P["white"], 0.1)', 'kit.box("rgb_led", 1.2, 1.2, 0.6, -5.2, -21.8, BT, P["white"], 0.1)'),
        ('kit.box("vbat_conn", 6.0, 4.0, 3.0, 0.0, -25.0, BT, P["plastic"], 0.1)', 'kit.box("vbat_conn", 7.6, 4.2, 4.0, 4.5, -25.6, BT, P["plastic"], 0.15)'),
        ('kit.part_anchor("rst", -3.9, -1.4, BT + 2.0)', 'kit.part_anchor("rst", -3.7, -1.3, BT + 2.6)'),
        ('kit.part_anchor("boot", -3.9, -8.9, BT + 2.0)', 'kit.part_anchor("boot", -3.7, -9.1, BT + 2.6)'),
        ('kit.part_anchor("rgb", -5.5, -21.7, BT + 1.4)', 'kit.part_anchor("rgb", -5.2, -21.8, BT + 1.4)'),
        ('kit.part_anchor("vbat", 0.0, -25.0, BT + 3.0)', 'kit.part_anchor("vbat", 4.5, -25.6, BT + 4.0)'),
        ('kit.part_anchor("usb", 0.0, 22.5, BT + 3.4)', 'kit.part_anchor("usb", 0.0, 21.5, BT + 3.4)'),
    ], "Re-measured on the ProS3 pinout card (about 15.85 px per mm from the pad pitch): the buttons are 3.6 x 3.0 mm with a black cap, the LiPo connector sits at the right of the bottom edge "
       "(not centred), the USB-C front overhangs the board edge by about 1.3 mm, and a STEMMA QT connector (3.4 x 6.2 mm, left of the middle) was added. Good to about 0.5 mm; connector "
       "and button heights are typical values, not from a drawing.",
    append='''kit.box("stemma_qt", 3.4, 6.2, 3.0, -3.7, 5.6, BT, P["plastic"], 0.15)     # STEMMA QT (JST SH), card position
''')


@fix("um-tinys3")
def _tinys3(cid):
    patch(cid, [
        ('kit.box("rst_btn", 2.2, 2.2, 1.4, -3.0, 2.4, BT, P["steel"], 0.2)', 'kit.box("rst_btn", 3.6, 3.0, 1.6, -3.0, 3.3, BT, P["steel"], 0.15)\nkit.cyl("rst_cap", 0.95, 0.5, -3.0, 3.3, BT + 1.6, P["ic"], 16)'),
        ('kit.box("boot_btn", 2.2, 2.2, 1.4, -3.0, -2.0, BT, P["steel"], 0.2)', 'kit.box("boot_btn", 3.6, 3.0, 1.6, -3.0, -1.1, BT, P["steel"], 0.15)\nkit.cyl("boot_cap", 0.95, 0.5, -3.0, -1.1, BT + 1.6, P["ic"], 16)'),
        ('kit.box("rgb_led", 1.2, 1.2, 0.6, -3.0, -15.6, BT, P["white"], 0.1)', 'kit.box("rgb_led", 1.2, 1.2, 0.6, -4.7, -14.9, BT, P["white"], 0.1)'),
        ('kit.part_anchor("rst", -3.0, 2.4, BT + 2.0)', 'kit.part_anchor("rst", -3.0, 3.3, BT + 2.6)'),
        ('kit.part_anchor("boot", -3.0, -2.0, BT + 2.0)', 'kit.part_anchor("boot", -3.0, -1.1, BT + 2.6)'),
        ('kit.part_anchor("rgb", -3.0, -15.6, BT + 1.4)', 'kit.part_anchor("rgb", -4.7, -14.9, BT + 1.4)'),
        ('kit.box("mcu", 6.9, 6.9, 1.2, 0.9, -7.8, BT, P["ic"], 0.05)', 'kit.box("mcu", 6.9, 6.9, 1.2, 0.9, -7.2, BT, P["ic"], 0.05)'),
        ('fam.chip_text("ESP32-S3", 0.8, 0.9, -7.8, BT + 1.21)', 'fam.chip_text("ESP32-S3", 0.8, 0.9, -7.2, BT + 1.21)'),
        ('kit.part_anchor("mcu", 0.9, -7.8, BT + 2.4)', 'kit.part_anchor("mcu", 0.9, -7.2, BT + 2.4)'),
    ], "RST and BOOT buttons (3.6 x 3.0 mm, black cap), RGB LED and chip position were re-measured on the TinyS3 pinout card (about 21.1 px per mm from the pad pitch), good to about 0.5 mm; "
       "button height is a typical value, not from a drawing.")


@fix("um-tinyc6")
def _tinyc6(cid):
    patch(cid, [
        ('kit.box("usb_c", 9.0, 6.0, 3.2, 0.0, 18.4, BT, P["steel"], 0.8)', 'kit.box("usb_c", 9.0, 7.5, 3.2, 0.0, 15.2, BT, P["steel"], 0.8)'),
        ('kit.box("mcu", 6.9, 6.9, 1.2, 0.0, -0.6, BT, P["ic"], 0.05)', 'kit.box("mcu", 5.4, 5.4, 0.9, 1.0, -6.8, BT, P["ic"], 0.05)'),
        ('fam.chip_text("ESP32-C6", 0.8, 0.0, -0.6, BT + 1.21)', 'fam.chip_text("ESP32-C6", 0.7, 1.0, -6.8, BT + 0.91)'),
        ('kit.box("rst_btn", 2.2, 2.2, 1.4, -4.6, 1.0, BT, P["steel"], 0.2)', 'kit.box("rst_btn", 3.4, 3.0, 1.6, -4.0, 0.0, BT, P["steel"], 0.15)\nkit.cyl("rst_cap", 0.95, 0.5, -4.0, 0.0, BT + 1.6, P["ic"], 16)'),
        ('kit.box("boot_btn", 2.2, 2.2, 1.4, 4.6, 1.0, BT, P["steel"], 0.2)', 'kit.box("boot_btn", 3.4, 3.0, 1.6, 4.1, 0.0, BT, P["steel"], 0.15)\nkit.cyl("boot_cap", 0.95, 0.5, 4.1, 0.0, BT + 1.6, P["ic"], 16)'),
        ('kit.box("rgb_led", 1.2, 1.2, 0.6, -3.5, -15.0, BT, P["white"], 0.1)', 'kit.box("rgb_led", 1.2, 1.2, 0.6, -4.75, -14.9, BT, P["white"], 0.1)'),
        ('kit.part_anchor("mcu", 0.0, -0.6, BT + 2.4)', 'kit.part_anchor("mcu", 1.0, -6.8, BT + 1.7)'),
        ('kit.part_anchor("usb", 0.0, 18.4, BT + 3.4)', 'kit.part_anchor("usb", 0.0, 15.2, BT + 3.4)'),
        ('kit.part_anchor("rst", -4.6, 1.0, BT + 2.0)', 'kit.part_anchor("rst", -4.0, 0.0, BT + 2.6)'),
        ('kit.part_anchor("boot", 4.6, 1.0, BT + 2.0)', 'kit.part_anchor("boot", 4.1, 0.0, BT + 2.6)'),
        ('kit.part_anchor("rgb", -3.5, -15.0, BT + 1.4)', 'kit.part_anchor("rgb", -4.75, -14.9, BT + 1.4)'),
    ], "The TinyC6 pinout card (about 22.2 px per mm from the pad pitch) shows the ESP32-C6 as a 5.4 mm QFN in the lower half of the board (the earlier model put a 6.9 mm block in the middle), "
       "a small flash chip between the two buttons, the buttons 3.4 x 3.0 mm and the USB-C front overhanging the edge by about 0.9 mm; all re-measured from the card (about 0.5 mm). "
       "Heights are typical values, not from a drawing.",
    append='''kit.box("flash", 4.0, 3.6, 0.9, -0.1, -0.5, BT, P["ic"], 0.05)           # small flash chip between the buttons, card position
''')


# ------------------------------------------------------------------ Waveshare
@fix("waveshare-rp2040-zero")
def _zero(cid):
    patch(cid, [
        ('kit.box("usb_c", 8.9, 7.4, 3.2, 0, 10.45, BT, P["steel"], 0.8)', 'kit.box("usb_c", 8.9, 7.4, 3.2, 0, 8.9, BT, P["steel"], 0.8)'),
        ('kit.box("boot_btn", 2.2, 2.2, 1.4, -5.2, -4.2, BT, P["steel"], 0.2)', 'kit.box("boot_btn", 3.9, 3.9, 1.4, -5.9, -5.35, BT, P["steel"], 0.2)\nkit.cyl("boot_cap", 1.1, 0.4, -5.9, -5.35, BT + 1.4, P["ic"], 16)'),
        ('kit.box("reset_btn", 2.2, 2.2, 1.4, 5.2, -4.2, BT, P["steel"], 0.2)', 'kit.box("reset_btn", 3.9, 3.9, 1.4, 4.3, -5.35, BT, P["steel"], 0.2)\nkit.cyl("reset_cap", 1.1, 0.4, 4.3, -5.35, BT + 1.4, P["ic"], 16)'),
    ], "The USB-C shell now overhangs the board edge by about 0.9 mm (it was 2.4 mm), the BOOT and RESET buttons are 3.9 mm squares at the positions of the wiki's front-view "
       "photo (BOOT left of centre, RESET right of it, both about 5 mm above the bottom pads) and the WS2812B RGB LED (2.7 mm) is drawn at the centre between them; "
       "all measured from the photo at about 10.3 px per mm (good to about 0.5 mm), heights are typical values. The board has no battery connector.",
    append='''kit.box("rgb_led", 2.7, 2.7, 0.8, 0.0, -4.7, BT, P["white"], 0.1)       # WS2812B on GP16, front view photo
''')


@fix("waveshare-rp2040-plus")
def _plus(cid):
    patch(cid, [
        ('kit.box("usb_c", 8.95, 7.0, 3.2, -0.5, 24.0, BT, P["steel"], 0.8)', 'kit.box("usb_c", 8.95, 7.4, 3.2, -0.5, 23.2, BT, P["steel"], 0.8)'),
        ('kit.box("mcu", 7.0, 7.0, 0.9, 0, -4.0, BT, P["ic"], 0.05)', 'kit.box("mcu", 7.0, 7.0, 0.9, 0.6, -8.6, BT, P["ic"], 0.05)'),
        ('fam.chip_text("RP2040", 0.9, 0, -4.0, BT + 0.91)', 'fam.chip_text("RP2040", 0.9, 0.6, -8.6, BT + 0.91)'),
        ('kit.box("boot_btn", 2.2, 2.2, 1.4, -4.5, 16.0, BT, P["steel"], 0.2)', 'kit.box("boot_btn", 3.6, 4.4, 1.4, -4.5, 3.4, BT, P["steel"], 0.2)\nkit.cyl("boot_cap", 1.1, 0.4, -4.5, 3.4, BT + 1.4, P["ic"], 16)'),
        ('kit.box("reset_btn", 2.2, 2.2, 1.4, 4.5, 16.0, BT, P["steel"], 0.2)', 'kit.box("reset_btn", 3.6, 4.4, 1.4, 4.8, 3.4, BT, P["steel"], 0.2)\nkit.cyl("reset_cap", 1.1, 0.4, 4.8, 3.4, BT + 1.4, P["ic"], 16)'),
        ('kit.part_anchor("mcu", 0, -4.0, BT + 2.0)', 'kit.part_anchor("mcu", 0.6, -8.6, BT + 2.0)'),
        ('kit.part_anchor("usb", -0.5, 24.0, BT + 2.6)', 'kit.part_anchor("usb", -0.5, 23.2, BT + 2.6)'),
        ('kit.part_anchor("boot", -4.5, 16.0, BT + 2.0)', 'kit.part_anchor("boot", -4.5, 3.4, BT + 2.0)'),
        ('kit.part_anchor("reset", 4.5, 16.0, BT + 2.0)', 'kit.part_anchor("reset", 4.8, 3.4, BT + 2.0)'),
    ], "Re-measured on the wiki's size photo (about 8.6 px per mm, it carries the 51 mm dimension): the BOOT and RESET buttons flank the flash chip about 3.4 mm above the board centre "
       "(the first model put them near the USB end), the RP2040 is 8.6 mm below the centre, and the flash chip, crystal, status LED and the 2-pin BAT connector at the bottom edge "
       "were added; good to about 0.5 mm. Body heights and the flash/crystal/BAT sizes are typical values, not from a drawing.",
    append='''kit.box("flash", 5.4, 5.2, 1.2, 0.0, 3.4, BT, P["ic"], 0.1)                 # SOIC-8 flash between the buttons
kit.box("crystal", 3.2, 2.5, 0.9, -2.1, -16.4, BT, P["steel"], 0.1)
kit.box("led", 0.8, 1.6, 0.6, -5.9, 21.1, BT, P["green"], 0.05)
kit.box("bat_jst", 6.4, 4.6, 4.5, -1.0, -22.0, BT, P["white"], 0.15)          # BAT connector, 2-pin
''')


# ------------------------------------------------------------------ LOLIN D1 mini shields
# Product photos (wemos.cc/_images/<shield>_<ver>_1_16x16.jpg, top views) show a blue PCB of 25.6 x 28.2 mm (same outline as the PIR
# dimension drawing), not the tan 25.4 x 34.3 D1-mini-sized board the first generation drew. Positions below are measured on
# the photos mapped onto that 25.6 x 28.2 mm frame (about 0.5 mm); heights are typical values.
SHIELD_OUTLINE = [(11.3, -14.1), (11.688, -14.049), (12.05, -13.899), (12.361, -13.661), (12.599, -13.35), (12.749, -12.988), (12.8, -12.6), (12.8, 12.6), (12.749, 12.988), (12.599, 13.35), (12.361, 13.661), (12.05, 13.899), (11.688, 14.049), (11.3, 14.1), (-11.3, 14.1), (-11.688, 14.049), (-12.05, 13.899), (-12.361, 13.661), (-12.599, 13.35), (-12.749, 12.988), (-12.8, 12.6), (-12.8, -6.2), (-10.8, -7.3), (-10.8, -12.6), (-10.749, -12.988), (-10.599, -13.35), (-10.361, -13.661), (-10.05, -13.899), (-9.688, -14.049), (-9.3, -14.1)]
SHIELD_BLUE = "(0.026, 0.127, 0.55)"
JST = 'P["white"]'
BLUEC = 'kit.mat("shield_blue_part", (0.05, 0.25, 0.75), 0, .4)'
SHIELD = {
 "battery": (["kit.box(\"tp5400\", 4.0, 5.0, 1.5, 2.7, 8.9, BT, P[\"ic\"], 0.1)", "fam.chip_text(\"TP5400\", 0.8, 2.7, 8.9, BT + 1.51)", "kit.part_anchor(\"charger\", 2.7, 8.9, BT + 2.1)",
   "kit.box(\"inductor\", 4.0, 4.0, 3.0, -4.8, 8.1, BT, P[\"steel\"], 0.2)", "kit.part_anchor(\"inductor\", -4.8, 8.1, BT + 3.6)",
   "kit.box(\"battery_port\", 8.4, 8.0, 6.0, -5.8, -10.1, BT, P[\"white\"], 0.2)", "kit.part_anchor(\"battery_port\", -5.8, -10.1, BT + 6.6)",
   "kit.box(\"usb_micro\", 7.7, 6.0, 2.9, 6.1, -11.1, BT, P[\"steel\"], 0.3)", "kit.part_anchor(\"usb\", 6.1, -11.1, BT + 3.5)",
   "kit.box(\"leds\", 3.0, 1.0, 0.6, 8.1, 12.5, BT, P[\"red\"], 0.1)", "kit.part_anchor(\"leds\", 8.1, 12.5, BT + 1.2)",
   "kit.box(\"a0_jumper\", 1.6, 3.2, 0.3, -1.9, -1.8, BT, P[\"gold\"], 0.05)", "kit.part_anchor(\"a0_jumper\", -1.9, -1.8, BT + 0.9)"],
   {'kit.pin_anchor("BAT", -5.0, -14.0, BT + 0.8)': 'kit.pin_anchor("BAT", -5.8, -13.0, BT + 6.6)'},
   "the battery connector (JST PH, bottom left) and the micro-USB port (bottom right) are both on the bottom edge, as in the photo (the first model had the USB port on the top edge); TP5400, inductor, LEDs and the A0 jumper pads are placed from the photo"),
 "dc-power": (["kit.box(\"mp2359\", 3.0, 2.9, 1.1, -3.9, 8.0, BT, P[\"ic\"], 0.05)", "fam.chip_text(\"MP2359\", 0.5, -3.9, 8.0, BT + 1.11)", "kit.part_anchor(\"regulator\", -3.9, 8.0, BT + 1.7)",
   "kit.box(\"inductor\", 3.6, 3.4, 3.0, 4.9, 5.8, BT, P[\"ic\"], 0.2)", "kit.part_anchor(\"inductor\", 4.9, 5.8, BT + 3.6)",
   "kit.box(\"dc_jack\", 12.7, 14.0, 11.0, -1.1, -10.2, BT, P[\"ic\"], 0.3)",
   "kit.cyl(\"j3_pad\", 0.9, 0.05, 7.1, -10.4, BT, P[\"gold\"], 20)", "kit.cyl(\"j3_pad\", 0.9, 0.05, 10.9, -10.4, BT, P[\"gold\"], 20)", "kit.part_anchor(\"input_terminal\", 9.0, -10.4, BT + 0.9)",
   "kit.box(\"schottky\", 4.3, 2.6, 2.1, 0.8, 1.7, BT, P[\"ic\"], 0.05)", "kit.box(\"schottky_in\", 5.0, 2.3, 2.1, -2.5, 12.1, BT, P[\"ic\"], 0.05)", "kit.part_anchor(\"diode\", 0.8, 1.7, BT + 2.7)"],
   {'kit.pin_anchor("VIN", -2.5, -15.8, BT + 0.8)': 'kit.pin_anchor("VIN", 10.9, -10.4, BT + 0.9)', 'kit.pin_anchor("GND_J3", 2.5, -15.8, BT + 0.8)': 'kit.pin_anchor("GND_J3", 7.1, -10.4, BT + 0.9)'},
   "the photo shows a black DC barrel jack at the bottom edge (about 12.7 mm wide; its depth is cut off by the photo edge, so the 14 mm length and 11 mm height are typical values) and two oval pads marked - and + at the bottom right, so the VIN and GND (J3) pin anchors now sit on those two pads; whether the sources call the pad pair or the jack J3 is not stated, so the barrel jack is drawn as a plain body"),
 "relay": (["kit.box(\"relay_body\", 15.6, 19.5, 15.3, -2.2, 4.3, BT, kit.mat(\"relay_blue\", (0.02, 0.2, 0.65), 0, .4), 0.3)", "kit.part_anchor(\"relay\", -2.2, 4.3, BT + 15.9)",
   "kit.box(\"mosfet\", 2.4, 2.9, 1.0, 7.4, 6.1, BT, P[\"ic\"], 0.05)", "kit.part_anchor(\"mosfet\", 7.4, 6.1, BT + 1.6)",
   "kit.box(\"terminal_block\", 15.9, 8.0, 10.0, -1.9, -10.1, BT, " + BLUEC + ", 0.2)", "kit.part_anchor(\"terminals\", -1.9, -10.1, BT + 10.6)"],
   {'kit.pin_anchor("NO", -2.54, -11.6, BT + 0.8)': 'kit.pin_anchor("NO", -6.9, -11.6, BT + 10.6)', 'kit.pin_anchor("COM", 0.0, -11.6, BT + 0.8)': 'kit.pin_anchor("COM", -2.1, -11.6, BT + 10.6)', 'kit.pin_anchor("NC", 2.54, -11.6, BT + 0.8)': 'kit.pin_anchor("NC", 2.9, -11.6, BT + 10.6)'},
   "the blue SRD relay (15.6 x 19.5 mm footprint measured on the photo) now covers the upper part of the board and the three-screw 5 mm terminal block (blue, 15.9 mm wide, depth/height typical) sits flush with the bottom edge; relay and terminal heights are typical values"),
 "buzzer": (["kit.box(\"buzzer_body\", 9.4, 10.0, 5.5, 0.0, -9.1, BT, P[\"ic\"], 0.4)", "kit.part_anchor(\"buzzer\", 0.0, -9.1, BT + 6.1)",
   "kit.box(\"transistor\", 2.5, 2.5, 1.1, -2.0, -0.1, BT, P[\"ic\"], 0.05)", "kit.part_anchor(\"transistor\", -2.0, -0.1, BT + 1.7)",
   "kit.box(\"jumpers\", 2.4, 8.8, 0.5, -6.5, 1.5, BT, P[\"steel\"], 0.05)", "kit.part_anchor(\"jumpers\", -6.5, 1.5, BT + 1.1)"], {},
   "the SMD buzzer (about 9.4 x 10 mm in the photo, black, height typical) sits at the bottom, not the middle, of the board and the solder-jumper pads for D5-D8 run along the left; transistor position from the photo"),
 "rgb-led": (["kit.box(\"led_chain\", 4.6, 4.6, 1.6, -0.3, 5.0, BT, P[\"white\"], 0.1)", "kit.part_anchor(\"leds\", -0.3, 5.0, BT + 2.2)",
   "kit.box(\"led_ring\", 4.6, 4.6, 1.6, -0.3, 9.6, BT, P[\"white\"], 0.1)", "kit.box(\"led_ring\", 4.6, 4.6, 1.6, -5.5, 6.6, BT, P[\"white\"], 0.1)", "kit.box(\"led_ring\", 4.6, 4.6, 1.6, 5.0, 6.6, BT, P[\"white\"], 0.1)",
   "kit.box(\"led_ring\", 4.6, 4.6, 1.6, -5.5, 0.9, BT, P[\"white\"], 0.1)", "kit.box(\"led_ring\", 4.6, 4.6, 1.6, 5.0, 0.9, BT, P[\"white\"], 0.1)", "kit.box(\"led_ring\", 4.6, 4.6, 1.6, -0.3, -2.5, BT, P[\"white\"], 0.1)",
   "kit.box(\"caps\", 8.0, 2.0, 1.5, 0.0, -2.0, BT, P[\"steel\"], 0.1)", "kit.part_anchor(\"caps\", 0.0, -2.0, BT + 2.1)",
   "kit.box(\"jumpers\", 8.0, 3.0, 2.0, 0.0, -9.0, BT, P[\"steel\"], 0.1)", "kit.part_anchor(\"jumpers\", 0.0, -9.0, BT + 2.6)"], {},
   "seven WS2812B LEDs (5 x 5 mm parts, drawn 4.6 mm so the measured positions do not overlap) are drawn where the photo shows them (a ring of six around one, centre LED slightly above the middle); the capacitors and jumpers are not visible in the photo and keep their earlier by-eye positions"),
 "micro-sd": (["kit.box(\"card_slot\", 15.3, 15.0, 1.9, 0.35, -6.4, BT, P[\"steel\"], 0.2)", "kit.part_anchor(\"card_slot\", 0.35, -6.4, BT + 2.5)",
   "kit.box(\"cs_jumper\", 6.0, 6.0, 1.0, 5.0, -9.0, BT, P[\"steel\"], 0.1)", "kit.part_anchor(\"cs_jumper\", 5.0, -9.0, BT + 1.6)"], {},
   "the microSD socket (15.3 x 15 mm measured on the photo, height 1.9 mm typical) is moved to the lower half of the board; the CS jumper is not visible in the photo and keeps its earlier by-eye position"),
 "ir": (["kit.box(\"ir_leds\", 1.4, 3.0, 0.8, -10.1, -10.1, BT, P[\"plastic\"], 0.1)", "kit.box(\"ir_leds\", 1.4, 3.0, 0.8, 10.4, -10.1, BT, P[\"plastic\"], 0.1)", "kit.box(\"ir_leds\", 2.4, 1.2, 0.8, -5.0, -13.4, BT, P[\"plastic\"], 0.1)", "kit.box(\"ir_leds\", 2.4, 1.2, 0.8, -2.5, 13.7, BT, P[\"plastic\"], 0.1)", "kit.part_anchor(\"leds\", -10.1, -10.1, BT + 1.4)",
   "kit.box(\"bss138\", 2.4, 2.9, 1.0, 0.3, 2.5, BT, P[\"ic\"], 0.05)", "kit.part_anchor(\"driver\", 0.3, 2.5, BT + 1.6)",
   "kit.box(\"irm_h638t\", 5.0, 5.0, 2.5, 2.8, -11.2, BT, P[\"ic\"], 0.1)", "fam.chip_text(\"IRM\", 0.8, 2.8, -11.2, BT + 2.51)", "kit.part_anchor(\"receiver\", 2.8, -11.2, BT + 3.1)",
   "kit.box(\"jumpers\", 4.0, 12.0, 0.5, 6.0, -8.0, BT, P[\"steel\"], 0.05)", "kit.part_anchor(\"jumpers\", 6.0, -8.0, BT + 1.1)"], {},
   "the four SMD IR LEDs (IR1-IR4 on the board silkscreen) sit at the four edges, the IRM-H638T receiver at the bottom and the BSS138 above it, as in the photo; the jumpers are not visible in the photo and keep their earlier by-eye position"),
 "oled-066": (["kit.box(\"oled_panel\", 18.0, 13.0, 1.9, -0.2, 7.7, BT, P[\"ic\"], 0.3)", "kit.part_anchor(\"display\", -0.2, 7.7, BT + 2.5)",
   "kit.box(\"button_mcu\", 4.0, 4.0, 1.0, 0.0, -2.0, BT, P[\"ic\"], 0.1)", "fam.chip_text(\"U2\", 0.8, 0.0, -2.0, BT + 1.01)", "kit.part_anchor(\"controller\", 0.0, -2.0, BT + 1.6)",
   "kit.box(\"key_1\", 2.6, 3.4, 1.8, -12.0, -10.3, BT, P[\"steel\"], 0.2)", "kit.part_anchor(\"key_1\", -12.0, -10.3, BT + 2.4)",
   "kit.box(\"key_2\", 2.6, 3.4, 1.8, 12.0, -10.3, BT, P[\"steel\"], 0.2)", "kit.part_anchor(\"key_2\", 12.0, -10.3, BT + 2.4)",
   "kit.box(\"addr_jumper\", 2.0, 2.0, 0.3, 6.0, -5.0, BT, P[\"gold\"], 0.05)", "kit.part_anchor(\"address_jumper\", 6.0, -5.0, BT + 0.9)",
   "kit.box(\"i2c_port\", 6.0, 4.0, 3.0, -6.0, -5.0, BT, P[\"white\"], 0.2)", "kit.part_anchor(\"i2c_port\", -6.0, -5.0, BT + 3.6)"], {},
   "the 0.66 inch OLED glass (about 18 mm wide, 13 mm of glass plus its flex tail) covers the upper part of the board and the two side buttons A and B sit on the left and right edges near the bottom, as in the photo (the photo's top edge is hidden by the display, so the vertical scale is about 1 mm uncertain); the controller, I2C port and address jumper are not visible and are placed by eye under/below the display"),
 "pir": (["kit.box(\"as312\", 3.0, 3.0, 1.5, -0.2, 2.3, BT, P[\"ic\"], 0.05)", "fam.chip_text(\"AS312\", 0.8, -0.2, 2.3, BT + 1.51)", "kit.part_anchor(\"sensor\", -0.2, 2.3, BT + 2.1)",
   "kit.box(\"jumpers\", 2.4, 6.0, 0.5, -9.0, -3.0, BT, P[\"steel\"], 0.05)", "kit.part_anchor(\"jumpers\", -9.0, -3.0, BT + 1.1)",
   "kit.box(\"p2_connector\", 6.0, 4.0, 3.0, 6.0, -8.0, BT, P[\"white\"], 0.2)", "kit.part_anchor(\"i2c_port\", 6.0, -8.0, BT + 3.6)",
   "kit.dome(\"window\", 6.8, -0.2, 2.3, BT + 1.5, P[\"white\"], 0.7)"], {},
   "the white Fresnel dome (13.6 mm across, measured on the photo) is a hemisphere centred 2.3 mm above the board centre instead of a flat disc at the centre; the jumper and connector positions are not visible in the photo and keep their earlier by-eye positions"),
}
SHIELD_SENSOR = {   # shields with a sensor on a small breakout tab (outline slot around the tab not modelled)
 "bh1750": ((-2.6, -3.4, 6.8, 4.6), (2.1, -12.7, 3.0, 1.8), "BH1750"),
 "hp303b": ((-2.7, -2.2, 6.4, 4.7), (2.0, -10.8, 4.1, 3.8), "HP303B"),
 "sht30": ((-2.8, -3.1, 6.8, 4.5), (-1.6, -8.9, 2.5, 2.5), "SHT30"),
}
SLOT_CUT = ("bh1750", "hp303b", "sht30")
SLOT_SHT30 = "_cuts = [(-7.9, -6.4, -11.4, 0.9), (6.3, 7.5, -11.4, 0.9), (-7.9, 7.5, -1.1, 0.9)]"
SLOT_CODE = ["_cuts = [(-8.0, -6.3, -13.2, 0.9), (6.2, 7.9, -13.2, 0.9), (-8.0, 7.9, -0.9, 0.9)]", "for _x0, _x1, _y0, _y1 in _cuts:",
             "    _o = kit.box(\"slot_cut\", _x1 - _x0, _y1 - _y0, 10.0, (_x0 + _x1) / 2, (_y0 + _y1) / 2, -4.0, pcb.data.materials[0])",
             "    _m = pcb.modifiers.new(\"s\", \"BOOLEAN\")", "    _m.object = _o", "    _m.operation = \"DIFFERENCE\"", "    kit.bpy.context.view_layer.objects.active = pcb",
             "    kit.bpy.ops.object.modifier_apply(modifier=\"s\")", "    kit.bpy.data.objects.remove(_o)"]
for _n, (_jst, _chip, _lbl) in SHIELD_SENSOR.items():
    _x, _y, _w, _h = _jst
    _cx, _cy, _cw, _ch = _chip
    SHIELD[_n] = ([f"kit.box(\"{_n}\", {_cw}, {_ch}, 1.0, {_cx}, {_cy}, BT, P[\"ic\"], 0.05)", f"fam.chip_text(\"{_lbl}\", 0.6, {_cx}, {_cy}, BT + 1.01)", f"kit.part_anchor(\"sensor\", {_cx}, {_cy}, BT + 1.6)",
                   f"kit.box(\"pullups\", 1.6, 0.8, 0.5, 0.2, -9.8, BT, P[\"ic\"], 0.05)", f"kit.box(\"pullups\", 1.6, 0.8, 0.5, 3.8, -8.9, BT, P[\"ic\"], 0.05)", "kit.part_anchor(\"pullups\", 0.2, -9.8, BT + 1.1)",
                   f"kit.box(\"jumper\", 2.0, 2.0, 0.3, 5.0, -11.5, BT, P[\"gold\"], 0.05)",
                   f"kit.part_anchor(\"{ {'bh1750':'adr_jumper','hp303b':'sdo_jumper','sht30':'addr_jumper'}[_n] }\", 5.0, -11.5, BT + 0.9)",
                   f"kit.box(\"i2c_port\", {_w}, {_h}, 3.0, {_x}, {_y}, BT, P[\"white\"], 0.2)", f"kit.part_anchor(\"i2c_port\", {_x}, {_y}, BT + 3.6)"] + ((SLOT_CODE if _n != "sht30" else [SLOT_SHT30] + SLOT_CODE[1:]) if _n in SLOT_CUT else []), {},
                  f"the I2C connector (JST SH, {_w} x {_h} mm) and the {_lbl} chip are on the small breakout tab at the bottom of the board, as in the photo (the first model put the connector on the top edge); "
                  + ("the U-shaped slot around the tab (two 1.7 mm legs and a 1.8 mm bar, boxes read off the photo, about 0.5 mm) is cut through the board; " if _n in SLOT_CUT else "the slot cut around the tab is not modelled; ")
                  + "the pull-up resistors and the address jumper are by eye")
for _n in ("bh1750", "hp303b", "sht30"):
    pass


SHIELD_HOLES = {   # small mounting holes read off the photos (about 1 mm); PIR keeps the four holes of its dimension drawing
    "battery": [(-8.8, 13.3), (11.7, -9.6)], "dc-power": [(4.2, 11.8), (-9.6, -9.5)], "relay": [(11.0, -12.1)], "buzzer": [(7.1, 11.5), (-8.9, -11.9)],
    "bh1750": [(7.0, 11.9), (-9.7, -13.1)], "hp303b": [(7.1, 11.8), (-9.8, -12.7)], "ir": [(7.0, 13.3), (-8.6, -13.2)], "micro-sd": [(7.1, 11.4)],
    "rgb-led": [(6.1, 12.1), (-8.7, -12.1)], "sht30": [(7.1, 11.5), (-9.5, -12.1)]}


def _shield(cid):
    n = cid.replace("lolin-shield-", "")
    p = R / cid / "build.py"
    t = p.read_text(encoding="utf-8")
    if "# W9" in t or n not in SHIELD:
        return
    import re
    lines, pins, note = SHIELD[n]
    t = re.sub(r'outline_board\("pcb", \[.*?\], BT, kit\.mat\("(pcb_\w+)", \(0\.55, 0\.42, 0\.25\)',
               lambda m: 'outline_board("pcb", ' + repr(SHIELD_OUTLINE) + ', BT, kit.mat("' + m.group(1) + '", ' + SHIELD_BLUE, t, flags=re.S)
    assert SHIELD_BLUE in t, cid
    out = []
    for ln in t.splitlines():
        s = ln.strip()
        if s.startswith("kit.drill(") or s.startswith('kit.torus("hole_ring"'):
            if n != "pir":
                continue
        if re.match(r'(kit\.box|fam\.chip_text|kit\.part_anchor|kit\.dome)\(', s) or s.startswith('kit.cyl("window"'):
            continue
        mp = re.match(r'(kit\.cyl\("pad", [\d.]+, [\d.]+, )(-?[\d.]+), (-?[\d.]+)(,.*)', s) or re.match(r'(kit\.pin_anchor\("\w+", )(-?[\d.]+), (-?[\d.]+)(,.*)', s)
        if s in pins:
            ln = pins[s]
        elif mp and n != "pir" and abs(float(mp.group(2))) == 11.43:
            ln = mp.group(1) + mp.group(2) + ", " + repr(round(float(mp.group(3)) + 3.15, 2)) + mp.group(4)
        out.append(ln)
    body = "\n".join(out)
    holes = "".join(f"kit.drill(pcb, 0.8, {hx}, {hy})\nkit.torus(\"hole_ring\", 1.1, 0.12, {hx}, {hy}, BT, P[\"tin\"])\n" for hx, hy in SHIELD_HOLES.get(n, ()))
    if holes:
        body = body.replace("\nkit.cyl(\"pad\"", "\n" + holes + "kit.cyl(\"pad\"", 1)
    i = body.rindex("kit.export()")
    body = body[:i] + "# W9 review additions (positions measured on the wemos.cc product photo)\n" + "\n".join(lines) + "\n" + body[i:]
    p.write_text(body + "\n", encoding="utf-8")
    _notes(cid, "PCB set to the blue of the product photo (the first model was tan) and, except for the PIR shield, the outline replaced by the 25.6 x 28.2 mm outline of the PIR dimension drawing, "
                "which the photos' proportions match (the first model drew a 34.3 mm tall D1-mini-sized board); header pads moved with it (first pad 12.6 mm above the centre, as on the PIR drawing), "
                "small mounting holes read off the photo (OLED shield: none drawn). " + note[0].upper() + note[1:] + ". Photo-measured positions are good to about 0.5 mm.")


for _n in list(SHIELD):
    FIXES["lolin-shield-" + _n] = _shield


# ------------------------------------------------------------------ Adafruit PCB colours (Eagle-based boards default to black)
_ADA_BLUE = ("adafruit-7seg-backpack-1-2in adafruit-bicolor-24-bargraph adafruit-bicolor-8x8-backpack adafruit-bss138-4ch-level-shifter "
             "adafruit-eink-2-13-tri-color adafruit-max98357-i2s-amp adafruit-microsd-breakout adafruit-oled-128x32-i2c adafruit-pam8302-amp "
             "adafruit-rfm69-rfm9x-breakout adafruit-tft-2-8-breakout-v2 adafruit-ultimate-gps ads1015 as7262 drv8871 ds1307 ds3231 ina260 tca9548a tcs34725 veml6070 veml6075 max31856 max31865 max9814 mcp9600 mcp9808 mprls pcf8523 si1145").split()
_ADA_COL = {i: ("(0.002, 0.10, 0.46)", "Adafruit blue") for i in _ADA_BLUE}
_ADA_COL["lps25"] = ("(0.0, 0.45, 0.2)", "green")
_ADA_COL["vl6180x"] = ("(0.0, 0.45, 0.2)", "green")
_ADA_COL["adxl343"] = ("(0.55, 0.04, 0.02)", "red")
_ADA_COL["adxl375"] = ("(0.30, 0.04, 0.38)", "purple")


def _ada_colour(cid):
    p = R / cid / "build.py"
    t = p.read_text(encoding="utf-8")
    if "# W9" in t or "colour=(0.02, 0.02, 0.025)" not in t:
        return
    rgb, nm = _ADA_COL[cid]
    t = t.replace("colour=(0.02, 0.02, 0.025)", "colour=" + rgb, 1).replace("kit.export()", "# W9 colour\nkit.export()", 1)
    extra = ""
    if cid in _TERM:
        old = 'blue = kit.mat("big_term", (0.1, 0.35, 0.75), 0.0, 0.5)'
        if old not in t:
            raise AssertionError(cid)
        t = t.replace(old, f'blue = kit.mat("big_term", {_TERM[cid][0]}, 0.0, 0.5)')
        extra = f" The screw terminal is drawn {_TERM[cid][1]}, as in the photo (the generic terminal colour was light blue)."
    p.write_text(t, encoding="utf-8")
    _notes(cid, f"PCB colour set to {nm}, as in the Adafruit product photo (the Eagle-based model defaulted to black)." + extra)


_TERM = {"drv8871": ("(0.1, 0.6, 0.25)", "green"), "adafruit-max98357-i2s-amp": ("(0.1, 0.6, 0.25)", "green"), "ina260": ("(0.05, 0.05, 0.06)", "black"), "max31856": ("(0.1, 0.6, 0.25)", "green"), "max31865": ("(0.1, 0.6, 0.25)", "green"), "mcp9600": ("(0.1, 0.6, 0.25)", "green")}
for _c in _ADA_COL:
    FIXES[_c] = _ada_colour


@fix("adafruit-neokey-1x4-qt")
def _neokey(cid):
    sw = "\n".join(
        f'kit.box("mx_switch", 14.0, 14.0, 11.6, {x}, 0.0, 1.6, kit.mat("mx_housing", (0.85, 0.85, 0.82), 0, .5), 0.4)\n'
        f'kit.box("keycap", 18.0, 18.0, 7.0, {x}, 0.0, 1.6 + 11.6, kit.mat("keycap_clear", (0.75, 0.78, 0.8), 0, .3, 0.8), 1.0)' for x in (-28.575, -9.525, 9.525, 28.575))
    patch(cid, [], "The four Cherry MX-style key switches and clear keycaps are added at the four 19.05 mm switch footprints found in the Eagle file (holes at x = -28.575, -9.525, 9.525, 28.575 mm); "
          "the Eagle file holds only the PCB footprints, so the switch body (14 x 14 x 11.6 mm) and keycap (18 x 18 x 7 mm) are typical MX dimensions, not from a drawing.", append=sw + "\n")


@fix("ina219")
def _ina219(cid):
    patch(cid, [], "The 2-position 3.5 mm screw terminal at the top edge (the product photo shows a green one) is added on the two through-hole pads the Eagle file has at (-1.8, 6.35) and (1.7, 6.35); "
          "its 7 x 7 x 8.5 mm body is the size of the 3.5 mm terminal blocks in the Adafruit DRV8871 Eagle file, not drawn from this board's file.",
          append='kit.box("terminal", 7.0, 7.0, 8.5, -0.05, 6.9, 1.6, kit.mat("term_green", (0.1, 0.6, 0.25), 0, .5), 0.2)\n'
                 'kit.cyl("screw", 1.5, 0.5, -1.8, 6.9, 1.6 + 8.5, kit.mat("term_screw", (0.72, 0.73, 0.75), 1, .3), 20)\n'
                 'kit.cyl("screw", 1.5, 0.5, 1.7, 6.9, 1.6 + 8.5, kit.mat("term_screw", (0.72, 0.73, 0.75), 1, .3), 20)\n')


# ------------------------------------------------------------------ DFRobot Gravity boards: JST-PH 2.0 connector instead of a 2.54 mm header
PH_HELPER = '''

def _ph_row(pins, x0, y, t=1.6, pitch=2.54, direction="x", label_side=-1, label_text=None, **kw):
    """DFRobot Gravity JST-PH 2.0 mm connector (white housing) on the row the first model drew as a 0.1 in header; pin anchors sit above the housing."""
    n = len(pins)
    pp = kit.palette()
    span = (n - 1) * pitch
    wid = (n - 1) * 2.0 + 4.9
    if direction == "x":
        cx = x0 + span / 2
        kit.box("ph_connector", wid, 6.0, 5.5, cx, y, t, pp["white"], 0.2)
        for i, pid in enumerate(pins):
            kit.pin_anchor(pid, cx + (i - (n - 1) / 2) * 2.0, y, t + 6.3)
    else:
        cy = y - span / 2
        kit.box("ph_connector", 6.0, wid, 5.5, x0, cy, t, pp["white"], 0.2)
        for i, pid in enumerate(pins):
            kit.pin_anchor(pid, x0, cy + ((n - 1) / 2 - i) * 2.0, t + 6.3)
'''
GRAVITY = {"dfrobot-ambient-light": 3, "dfrobot-vibration-motor": 3, "dfrobot-soil-moisture-analog": 3, "dfrobot-sound-sensor": 3,
           "dfrobot-urm09-ultrasonic": 3, "dfrobot-capacitive-soil-sen0193": 3, "dfrobot-lcd1602-i2c": 4, "dfrobot-mlx90614-sen0206": 4}


def _gravity(cid):
    p = R / cid / "build.py"
    t = p.read_text(encoding="utf-8")
    if "# W9" in t or "fam.header_row(" not in t:
        return
    t = t.replace("import kit, fam\n", "import kit, fam\n# W9 review: Gravity connector helper" + PH_HELPER, 1).replace("fam.header_row(", "_ph_row(")
    p.write_text(t, encoding="utf-8")
    n = GRAVITY[cid]
    _notes(cid, f"The product photo (DFRobot wiki) shows a white {n}-pin JST-PH 2.0 mm Gravity connector, not a 2.54 mm pin header, so the header pins are replaced by a PH housing (typical size 5.5 mm high, "
                f"not from a drawing) with the pin anchors above it on the 2.0 mm pitch of the PH connector. Position of the connector is the first model's by-eye row position; the photo shows the same edge.")


for _c in GRAVITY:
    FIXES[_c] = _gravity


@fix("pololu-drv8833")
def _drv8833(cid):
    patch(cid, [('kit.mat("pcb_red", (0.42, 0.05, 0.06), 0, .5)', 'kit.mat("pcb_green", (0.04, 0.32, 0.1), 0, .5)')],
          "PCB colour set to green, as in the current Pololu product photo (the first model was red).")


@fix("pololu-drv8834")
def _drv8834(cid):
    patch(cid, [('kit.mat("pcb_green", (0.04, 0.32, 0.1), 0, .5)', 'kit.mat("pcb_white", (0.85, 0.84, 0.8), 0, .5)')],
          "PCB colour set to white, as in the Pololu product photo (the first model was green).")


@fix("pmsa003i")
def _pmsa(cid):
    patch(cid, [], "The PMSA003 particle sensor itself (blue metal body, about 35 x 38 mm footprint and 12 mm height, sizes taken from the photo's proportions, not from a datasheet or the Eagle file) is added on the board, as in the Adafruit product photo; the Eagle file holds only the breakout PCB. Its placement over the far end of the board is by eye.",
          append='kit.box("pm_sensor", 35.0, 38.0, 12.0, 0.0, 6.4, 1.6, kit.mat("plantower_blue", (0.0, 0.5, 0.78), 1, .35), 0.5)\n')


@fix("dfrobot-i2c-mux-dfr0576")
def _mux(cid):
    code = ("for _r, _y in enumerate((-6.4, -8.9, -11.4)):\n"
            "    for _k in range(8):\n"
            "        kit.male_pin('port_pin', -13.5 + _k * 2.54, _y, BT, P['gold'], kit.mat('port_row_%d' % _r, [(0.75, 0.05, 0.05), (0.05, 0.2, 0.75), (0.05, 0.55, 0.15)][_r], 0, .5), below=True)\n")
    patch(cid, [], "The eight I2C ports are added as three rows of eight 2.54 mm male pins (red, blue and green plastic as in the DFRobot photo, 24 pins), placed by eye on the left of the board; "
          "the photo also shows a 4-pin PH input connector near the top right, not modelled. The 24 channel pins are not part of this part's pin list, so they have no anchors.", append=code)


def _xbtn(nm, x, y):
    return (f'kit.box("{nm}", 2.4, 1.8, 0.9, {x}, {y}, BT, P["steel"], 0.1)\n'
            f'kit.cyl("{nm}_cap", 0.5, 0.3, {x}, {y}, BT + 0.9, P["ic"], 16)\n')


@fix("seeed-xiao-esp32s3")
def _xiao_s3(cid):
    patch(cid, [], "The R (reset) and B (boot) buttons at the two top corners beside the USB-C connector and the U.FL antenna connector at the bottom left were added by measuring Seeed's front pinout image "
          "(about 7.2 px per mm, good to about 0.5 mm); the 2.4 x 1.8 mm button size and the 3 x 3 x 1.25 mm U.FL body are approximate.",
          append=_xbtn("reset_btn", -7.7, 9.3) + _xbtn("boot_btn", 7.7, 9.3) + 'kit.box("ufl", 3.0, 3.0, 1.25, -4.9, -8.9, BT, P["steel"], 0.1)\n')


@fix("seeed-xiao-esp32c6")
def _xiao_c6(cid):
    patch(cid, [], "The R (reset) and B (boot) buttons beside the USB-C connector, the U.FL antenna connector (bottom left) and the ceramic chip antenna (bottom right) were added by measuring Seeed's front pinout image "
          "(about 7.1 px per mm, good to about 0.5 mm); the button size, U.FL body (3 x 3 x 1.25 mm) and antenna height are approximate.",
          append=_xbtn("reset_btn", -6.4, 9.6) + _xbtn("boot_btn", 6.5, 9.6) + 'kit.box("ufl", 3.0, 3.0, 1.25, -4.6, -9.1, BT, P["steel"], 0.1)\n'
                 'kit.box("chip_antenna", 6.6, 2.0, 0.8, 3.2, -9.1, BT, kit.mat("ceramic_ant", (0.7, 0.68, 0.6), 0, .5), 0.1)\n')


@fix("seeed-xiao-rp2350")
def _xiao_rp2350(cid):
    patch(cid, [], "The R (reset) and B (boot) buttons at the bottom corners and the RGB LED next to the USB-C connector were added from Seeed's product photo of the XIAO RP2350 "
          "(R and B at the two corners of the edge opposite USB, RGB beside the connector); positions are by eye to about 1 mm and the 2.4 x 1.8 mm button size is approximate.",
          append=_xbtn("reset_btn", -4.3, -8.9) + _xbtn("boot_btn", 4.3, -8.9) + 'kit.box("rgb_led", 1.6, 1.6, 0.6, 6.6, 9.0, BT, P["white"], 0.1)\n')


def _tactb(nm, x, y):
    return (f'kit.box("{nm}", 3.7, 4.8, 1.8, {x}, {y}, BT, P["steel"], 0.15)\n'
            f'kit.cyl("{nm}_cap", 1.0, 0.4, {x}, {y}, BT + 1.8, P["ic"], 16)\n')


def _joystick(x, y):
    return (f'kit.box("joystick", 7.6, 7.6, 3.0, {x}, {y}, BT, P["steel"], 0.3)\n'
            f'kit.cyl("joystick_cap", 2.2, 1.8, {x}, {y}, BT + 3.0, P["ic"], 24)\n')


@fix("waveshare-pico-lcd-1-14")
def _pico_lcd114(cid):
    patch(cid, [('kit.box("lcd_glass", 14.9, 24.9, 1.4, 0, 8.0, BT,', 'kit.box("lcd_glass", 14.9, 24.9, 1.4, 0, -0.5, BT,'), ('kit.part_anchor("lcd", 0, 8.0, 3.2)', 'kit.part_anchor("lcd", 0, -0.5, 3.2)')],
          "The LCD is centred on the board and the 5-way joystick (left end) and the two buttons A and B (right end) of the product photo are added; positions are measured on the Waveshare wiki photo (about 6.9 px per mm, "
          "good to about 1 mm; the photo's left-right order is kept along the board's long axis, the up-down order along the short axis is assumed). The first model had the glass 8 mm off centre and no controls. "
          "Joystick (7.6 x 7.6 mm) and button (3.7 x 4.8 mm) sizes are from the photo; heights are typical.",
          append=_joystick(0.0, -20.5) + _tactb("key_a", 6.6, 22.4) + _tactb("key_b", -5.6, 22.4))


@fix("waveshare-pico-lcd-1-3")
def _pico_lcd13(cid):
    patch(cid, [('kit.box("lcd_glass", 23.4, 23.4, 1.4, 0, 9.0, BT,', 'kit.box("lcd_glass", 23.4, 23.4, 1.4, 0, 1.9, BT,'), ('kit.part_anchor("lcd", 0, 9.0, 3.2)', 'kit.part_anchor("lcd", 0, 1.9, 3.2)'),
                ('kit.box("key_a", 2.4, 2.4, 1.2, 5.0, -16.0, BT, P["steel"], 0.2)\n', ''), ('kit.box("key_b", 2.4, 2.4, 1.2, 9.0, -16.0, BT, P["steel"], 0.2)\n', ''),
                ('kit.box("key_x", 2.4, 2.4, 1.2, 5.0, -20.0, BT, P["steel"], 0.2)\n', ''), ('kit.box("key_y", 2.4, 2.4, 1.2, 9.0, -20.0, BT, P["steel"], 0.2)\n', ''),
                ('kit.box("joystick", 4.5, 4.5, 2.0, -5.0, -18.0, BT, P["steel"], 0.3)\n', ''),
                ('kit.part_anchor("keys", 7.0, -18.0, 2.8)', 'kit.part_anchor("keys", 2.0, 21.8, 3.8)'), ('kit.part_anchor("joystick", -5.0, -18.0, 3.6)', 'kit.part_anchor("joystick", 0.0, -20.1, 5.2)')],
          "The LCD is centred and the 5-way joystick (left end) and the four buttons A, B, X, Y (right end) of the product photo are added; positions are measured on the Waveshare wiki photo (about 5.1 px per mm, "
          "good to about 1 mm; the photo's left-right order is kept along the board's long axis, the up-down order is assumed). The first model had the glass 9 mm off centre and the four keys and the joystick together at one end (small blocks). "
          "Joystick and button sizes are from the photo; heights are typical.",
          append=_joystick(0.0, -20.1) + _tactb("key_a", 10.6, 21.8) + _tactb("key_b", 4.6, 21.8) + _tactb("key_x", -2.0, 21.8) + _tactb("key_y", -9.3, 21.8))


def _pico_2ch(cid, label):
    term = ('kit.box("terminal_ch0", 10.5, 8.5, 9.5, -5.0, -21.5, BT, P["green"], 0.3)' + chr(10) +
            'kit.box("terminal_ch1", 10.5, 8.5, 9.5, 5.0, 21.5, BT, P["green"], 0.3)' + chr(10) +
            'kit.box("jumper_ch0", 2.6, 7.6, 2.5, -1.0, -14.5, BT, kit.mat("jumper_yellow", (0.9, 0.7, 0.05), 0, .5), 0.1)' + chr(10) +
            'kit.box("jumper_ch1", 2.6, 7.6, 2.5, 1.0, 14.5, BT, kit.mat("jumper_yellow", (0.9, 0.7, 0.05), 0, .5), 0.1)')
    patch(cid, [('kit.box("connector", 12.0, 8.0, 8.0, 0, 16.0, BT, P["plastic"], 0.4)', term), ('kit.part_anchor("connector", 0, 16.0, 5.6)', 'kit.part_anchor("connector", 5.0, 21.5, BT + 9.5)')],
          "The Waveshare product photo (Pico-" + label + ") shows two green 3-pole screw terminals, one at each end of the board on opposite long edges (Channel0 and Channel1), each with a yellow 3-pin jumper header beside it; "
          "the first model drew one 12 x 8 mm block. Terminals (10.5 x 8.5 x 9.5 mm) and jumpers (2.6 x 7.6 mm) are sized and placed from the photo to about 1.5 mm; their heights are typical values.")


@fix("waveshare-pico-2ch-rs485")
def _pico_rs485(cid):
    _pico_2ch(cid, "2CH-RS485")


@fix("waveshare-pico-2ch-rs232")
def _pico_rs232(cid):
    _pico_2ch(cid, "2CH-RS232")


@fix("sparkfun-electret-mic")
def _sf_mic(cid):
    patch(cid, [], "The electret capsule (a 9.7 mm diameter, 6.5 mm tall can, typical size, not from the Eagle file) is added over the board end that carries the two capsule solder pads at x = -7.08 mm, "
          "as in the SparkFun product photo; the Eagle file holds only the PCB.",
          append='kit.cyl("electret_can", 4.85, 6.5, -5.0, 0.0, 1.6, kit.mat("steel_can", (0.72, 0.73, 0.75), 1, .35), 40)\nkit.cyl("electret_mesh", 4.2, 0.1, -5.0, 0.0, 8.1, kit.palette()["ic"], 40)\n')


def _qtpy_castellated(cid):
    code = ('_pcb = kit.bpy.data.objects["pcb"]\n'
            'for _h in g["headers"]:\n'
            '    for _p in _h["pins"]:\n'
            '        _ex = 8.89 if _p["x"] > 0 else -8.89\n'
            '        kit.drill(_pcb, 0.5, _ex, _p["y"])\n'
            '        kit.torus("castellation", 0.5, 0.12, _ex, _p["y"], 1.6, kit.palette()["gold"])\n')
    patch(cid, [], "Castellated edge pads (half-holes in the board edge, a gold ring in each) are added at the pin rows' pitch on both long edges. Adafruit's product page says the board has Seeed XIAO-compatible castellated pads "
          "so it can be soldered flat, but the Eagle file used here carries only the 0.1 inch through-hole pads, so the exact half-hole position (centred on the edge, 0.5 mm radius, in line with each through-hole pad) is assumed, not measured.",
          append=code)


FIXES["adafruit-qt-py-rp2040"] = _qtpy_castellated
FIXES["adafruit-qt-py-esp32-s3"] = _qtpy_castellated


@fix("arduino-nano-esp32")
def _nano_esp32(cid):
    mod = '''kit.box("nora_w106_pcb", 14.3, 10.4, 0.5, -14.4, 0, BT, kit.mat("module_pcb", (0.02, 0.03, 0.05), 0, .5), 0.05)
kit.box("nora_w106", 10.4, 9.5, 1.4, -12.85, 0, BT + 0.5, P["steel"], 0.2)
kit.text("NORA-W106", 0.9, -12.85, 0, BT + 1.92, P["ic"])
for _k in range(5):
    kit.box("nora_antenna", 0.35, 8.0, 0.03, -20.9 + _k * 0.65, 0, BT + 0.5, kit.mat("gold_mod", (0.9, 0.68, 0.32), 1, .3))'''
    patch(cid, [('kit.box("nora_w106", 10.3, 14.3, 1.8, -2.0, 0, BT, P["steel"], 0.2)', mod),
                ('kit.text("NORA-W106", 1.2, -2.0, 0, BT + 1.82, P["ic"])\n', ''),
                ('kit.part_anchor("module", -2.0, 0, BT + 2.6)', 'kit.part_anchor("module", -12.85, 0, BT + 2.0)'),
                ('kit.box("buck", 3.0, 3.0, 1.0, -13.0, -2.5, BT, P["ic"], 0.05)', 'kit.box("buck", 3.0, 3.0, 1.0, -3.0, -2.5, BT, P["ic"], 0.05)'),
                ('kit.part_anchor("regulator", -13.0, -2.5, BT + 1.8)', 'kit.part_anchor("regulator", -3.0, -2.5, BT + 1.8)')],
          "The NORA-W106 is redrawn from the u-blox NORA-W10 data sheet (UBX-21036702 R05, section 5.1, Figure 5): module PCB 10.4 x 14.3 mm, 0.5 mm thick, 1.9 mm overall height, shield about 10.4 x 9.5 mm leaving an antenna zone of about 3.5 mm "
          "(measured on the figure, about 0.2 mm). In the ABX00083 data sheet photo the module sits at the end of the board opposite the USB-C connector with its antenna end at the board edge and its long side along the board, "
          "so it is turned and moved there (the first model had it across the board, mid-board). The gold meander is schematic, not the real antenna trace. The buck regulator box was in the module's new place and moved to a free spot by eye; "
          "the remaining small parts keep their earlier by-eye positions.")


@fix("arduino-nano-rp2040-connect")
def _nano_connect(cid):
    mod = '''kit.box("nina_module_pcb", 14.0, 10.0, 0.8, -14.1, 0, BT, kit.mat("module_pcb", (0.02, 0.03, 0.05), 0, .5), 0.05)
kit.box("nina_w102", 10.2, 9.6, 1.4, -12.2, 0, BT + 0.8, P["steel"], 0.15)
for _k in range(5):
    kit.box("nina_pifa", 0.35, 8.0, 0.03, -20.4 + _k * 0.7, 0, BT + 0.8, kit.mat("gold_mod", (0.9, 0.68, 0.32), 1, .3))'''
    patch(cid, [('kit.box("nina_w102", 13.5, 10.6, 2.4, -14.1, 0, BT, P["steel"], 0.15)', mod), ('kit.part_anchor("wifi", -14.1, 0, BT + 2.4)', 'kit.part_anchor("wifi", -12.2, 0, BT + 2.2)')],
          "The NINA-W102 is redrawn from the u-blox NINA-W10 data sheet (UBX-17065507 R17, section 5.2, Figure 7 and Table 19): module PCB 14.0 x 10.0 mm, shield cover and PCB 2.2 mm thick, the PIFA antenna zone "
          "3.8 mm long at one end (3.8 mm overall height at the antenna). The shield is drawn 10.2 mm long over the rest of the module and a schematic gold meander marks the 3.8 mm antenna zone, placed at the board's "
          "left end edge (the data sheet does not say which board edge the antenna faces; that placement is assumed from the Arduino board photo). The meander is not the real antenna.")


@fix("lolin-s3")
def _lolin_s3(cid):
    ant = "".join(f'kit.box("antenna", 11.0, 0.35, 0.03, 0.2, {round(30.4 + k * 1.0, 2)}, BT + 0.8, kit.mat("gold_mod", (0.9, 0.68, 0.32), 1, .3))\n' for k in range(5))
    patch(cid, [], "The WROOM module's antenna end is now drawn: a 0.8 mm module PCB of 18 x 25.5 mm (ESP32-S3-WROOM-1 dimensions, as used in the Espressif dev-kit models of this site) whose last 6.3 mm "
          "(the antenna zone) overhangs the top board edge, with a schematic gold meander (not the real trace). The 16.4 x 19.45 mm shield box from the LOLIN drawing is unchanged.",
          append='kit.box("module_pcb", 18.0, 25.5, 0.8, 0.2, 23.15, BT, kit.mat("module_pcb", (0.02, 0.03, 0.05), 0, .5), 0.05)\n' + ant)


@fix("sparkfun-qwiic-fuel-gauge-max17048")
def _sf_fuel(cid):
    p = R / cid / "build.py"
    t = p.read_text(encoding="utf-8")
    if "# W9" in t or "colour=(0.55, 0.0, 0.0)" not in t:
        return
    p.write_text(t.replace("colour=(0.55, 0.0, 0.0)", "colour=(0.02, 0.02, 0.025)", 1).replace("kit.export()", "# W9 colour\nkit.export()", 1), encoding="utf-8")
    _notes(cid, "PCB colour set to black, as in the SparkFun product photo (the SparkFun Eagle boards default to red here; this newer board is black).")


def _wsterm(cid, force=False):
    import re
    p = R / cid / "build.py"
    t = p.read_text(encoding="utf-8")
    if "# W9" in t and not force:
        return
    t2 = re.sub(r'(kit\.box\("[a-z_0-9]*terminal[a-z_0-9]*", [^\n]*?)P\["plastic"\]', r'\1P["green"]', t)
    if t2 == t:
        return
    p.write_text(t2.replace("kit.export()", "# W9 colour\nkit.export()", 1), encoding="utf-8")
    _notes(cid, "The screw-terminal blocks are drawn green, as in the Waveshare product photos (checked on the 2-CH RS485 HAT and the Current/Power Monitor HAT; the first model drew them black).")


for _c in ("waveshare-2ch-can-fd-hat waveshare-2ch-can-hat waveshare-2ch-rs485-hat waveshare-current-power-monitor-hat waveshare-pico-can-b "
           "waveshare-rs485-can-hat-b waveshare-rs485-can-hat waveshare-stepper-motor-hat").split():
    FIXES[_c] = _wsterm


def _rebuild(cid, text, note):
    p = R / cid / "build.py"
    if "# W9" in p.read_text(encoding="utf-8"):
        return
    p.write_text(text, encoding="utf-8")
    _notes(cid, note)


@fix("dfrobot-ir-obstacle")
def _ir_obstacle(cid):
    _rebuild(cid, '''"""DFRobot Gravity digital adjustable IR proximity sensor (SEN0019). Units: mm. Z up, cylinder lying on the table, lens end toward +X.
# W9 review: rebuilt from the wiki dimension drawing (45 mm long, 18 mm diameter, nuts 23.2 mm) and product photo: an M18 threaded cylinder with a cable, not a PCB."""
import kit, fam
kit.start()
P = kit.palette()
Z = 11.6                       # axis height: the 23.2 mm nuts rest on the table
yel = kit.mat("m18_yellow", (0.85, 0.55, 0.02), 0, .5)
blk = kit.mat("m18_black", (0.02, 0.02, 0.025), 0, .6)
lens = kit.mat("ir_lens_dark_red", (0.18, 0.02, 0.03), 0, .2)
kit.cyl("body", 9.0, 41.5, -1.25, 0, Z, yel, 48, axis="X")
kit.cyl("nut_a", 11.6, 4.0, 6.0, 0, Z, blk, 6, axis="X")
kit.cyl("nut_b", 11.6, 4.0, 11.0, 0, Z, blk, 6, axis="X")
kit.cyl("lens_cap", 9.0, 3.0, 21.0, 0, Z, lens, 48, axis="X")
kit.cyl("emitter_lens", 3.0, 0.4, 22.6, -3.8, Z, kit.mat("ir_lens2", (0.3, 0.04, 0.05), 0, .2), 24, axis="X")
kit.cyl("receiver_lens", 3.0, 0.4, 22.6, 3.8, Z, kit.mat("ir_lens3", (0.3, 0.04, 0.05), 0, .2), 24, axis="X")
kit.cyl("cable", 2.2, 22.0, -33.0, 0, Z, blk, 20, axis="X")
for pid, y, col in (("VCC", -1.6, (0.35, 0.18, 0.05)), ("GND", 0.0, (0.05, 0.2, 0.7)), ("OUT", 1.6, (0.02, 0.02, 0.025))):
    kit.cyl("wire_" + pid, 0.5, 7.0, -47.5, y, Z, kit.mat("wire_" + pid, col, 0, .5), 10, axis="X")
    kit.pin_anchor(pid, -51.2, y, Z)
kit.part_anchor("emitter", 22.8, -3.8, Z)
kit.part_anchor("receiver", 22.8, 3.8, Z)
kit.part_anchor("connector", -44.0, 0, Z + 1.5)
kit.export()
''', "Rebuilt: the wiki's dimension drawing and product photo show an M18 threaded cylinder (45 mm long, 18 mm body, two 23.2 mm nuts) with a three-wire cable (brown 5V, blue GND, black signal), "
     "not a 45 x 18 mm circuit board with a header as the first model drew. Overall length, diameters and the wire colours are from the wiki; the nut thickness, hex shape, lens-cap length and cable length are "
     "approximate, and the emitter and receiver lenses are placed by eye on the lens face. The pin anchors sit at the wire tips.")


@fix("dfrobot-o2-sensor-sen0322")
def _o2(cid):
    _rebuild(cid, '''"""DFRobot Gravity electrochemical oxygen sensor (SEN0322). Units: mm. Z up, board bottom at z=0, sensing cell on top.
# W9 review: board 37 x 27 mm with the sensor cell standing on it (total height 24.5 mm, wiki), Gravity PH connector at the front edge."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
fam.board(37.0, 27.0, BT, (0.02, 0.02, 0.025), holes=[(-15.5, 10.5), (15.5, 10.5), (-15.5, -10.5), (15.5, -10.5)], hole_r=1.6)
kit.cyl("sensing_cell", 10.5, 22.9, 0.0, 2.0, BT, kit.mat("o2_cell", (0.55, 0.62, 0.72), 0, .5), 40)
kit.cyl("cell_top", 9.5, 0.1, 0.0, 2.0, BT + 22.8, P["ic"], 40)
kit.box("ph_connector", 10.9, 6.0, 5.5, 0.0, -11.5, BT, P["white"], 0.2)
for pid, x in (("SDA", -3.0), ("SCL", -1.0), ("GND", 1.0), ("VCC", 3.0)):
    kit.pin_anchor(pid, x, -11.5, BT + 6.3)
kit.part_anchor("cell", 0.0, 2.0, BT + 23.0)
kit.part_anchor("board", -12.0, 8.0, BT + 0.5)
kit.part_anchor("connector", 0.0, -11.5, BT + 6.3)
kit.export()
''', "Rebuilt: the wiki photo shows a black 37 x 27 mm board with the electrochemical cell standing on it (24.5 mm overall height from the wiki), not a white housing box. "
     "Cell diameter (21 mm), its placement 2 mm above the board centre, the four corner holes and the 4-pin JST-PH Gravity connector (instead of loose posts) are approximate, placed from the photo by eye.")


@fix("dfrobot-pm25-laser-sen0177")
def _pm25(cid):
    p = R / cid / "build.py"
    t = p.read_text(encoding="utf-8")
    if "# W9" in t:
        return
    old = 'kit.box("housing", 65.0, 42.0, 23.0, 0.0, 0.0, 0.0, P["white"], 1.0)'
    assert old in t
    t = t.replace(old, 'kit.box("housing", 65.0, 42.0, 23.0, 0.0, 0.0, 0.0, P["ic"], 1.0)   # W9: the sensor is black in the photo\nkit.cyl("fan_port", 8.5, 0.4, 20.0, 0.0, 23.0, P["mesh"], 40)')
    t = t.replace('kit.box("label", 40.0, 0.2, 14.0, 0.0, 21.0, 4.0, P["silk"], 0.0)', 'kit.box("label", 30.0, 0.2, 10.0, -8.0, 21.0, 5.0, P["silk"], 0.0)')
    p.write_text(t, encoding="utf-8")
    _notes(cid, "The housing is now black, as in the DFRobot product photo (it was white), with a round fan opening on top; the photo also shows a separate PM2.5 adapter board that is not modelled. "
                "Size is still the wiki's 65 x 42 x 23 mm and the fan opening is placed by eye.")


@fix("dfrobot-water-flow-sen0216")
def _flow(cid):
    p = R / cid / "build.py"
    t = p.read_text(encoding="utf-8")
    if "# W9" in t:
        return
    old = 'kit.box("housing", 36.0, 26.0, 26.0, 0.0, 0.0, 0.0, P["white"], 1.0)'
    assert old in t
    new = ('kit.cyl("turbine_housing", 13.0, 26.0, 0.0, 0.0, 0.0, P["white"], 48)   # W9: round turbine body\n'
           'kit.box("channel", 36.0, 13.0, 13.0, 0.0, 0.0, 6.5, P["white"], 1.0)\n'
           'kit.cyl("lead", 1.8, 12.0, 0.0, 0.0, 26.0, P["ic"], 16)')
    p.write_text(t.replace(old, new), encoding="utf-8")
    _notes(cid, "The body is drawn as the photo shows it: a round turbine housing (26 mm across, 26 mm high) with a 36 mm in-line channel carrying the two fittings, and a black lead stub on top "
                "(the first model was one 36 x 26 x 26 mm box). The wiki gives the overall length and body size only, so the housing diameter and channel width are approximate.")


@fix("icm20948")
def _icm(cid):
    p = R / cid / "build.py"
    t = p.read_text(encoding="utf-8")
    if "MPU-9250_ICM20948" not in t:
        return
    p.write_text(t.replace("MPU-9250_ICM20948", "ICM-20948"), encoding="utf-8")
    _notes(cid, "The chip label read MPU-9250 because the Eagle file's part value is 'MPU-9250_ICM20948'; it now reads ICM-20948.")


# ------------------------------------------------------------------ M5Stack Units (shared template of batch_m5_1..5)
M5_TERMINAL = {"m5-adc": 2, "m5-dac": 2, "m5-can": 4}          # orange HT3.96 terminal at the far end (docs drawing for ADC, photos for DAC and CAN)
M5_PORT_COL = {"PORT.A": ("(0.75, 0.04, 0.05)", "red"), "PORT.B": ("(0.02, 0.02, 0.025)", "black"), "PORT.C": ("(0.05, 0.2, 0.75)", "blue")}


def _m5(cid):
    import re
    p = R / cid / "build.py"
    t = p.read_text(encoding="utf-8")
    if "# W9" in t or 'kit.box("grove", 4.0, 8.4, 4.0, W / 2 + 2.0' not in t:
        return
    title = t[:t.index('"""', 3) + 3]
    m = re.search(r"W, D, H = ([\d.]+), ([\d.]+), ([\d.]+)", t)
    W, D, H = (float(x) for x in m.groups())
    pins = re.search(r"PINS = (\[.*?\])", t).group(1)
    a = t.index('kit.box("case"')
    b = t.index('kit.box("grove"')
    tops = "\n".join(t[a:b].splitlines()[1:])
    # extra parts a generator placed after the connector anchor (boxes + their part anchors): keep them
    c0 = t.find('kit.part_anchor("connector"')
    if c0 >= 0 and "PINS = " in t[c0:]:
        rest = t[c0:t.index("PINS = ", c0)].splitlines()[1:]
        tops = "\n".join([tops] + [ln for ln in rest if ln.strip()])
    cj = json.loads((R / cid / "component.json").read_text(encoding="utf-8"))
    conn = next((q["text"] for q in cj["parts"] if q["id"] == "connector"), "")
    port = (re.findall(r"PORT\.[ABC]", conn) or ["PORT.A"])[0]
    pcol, pname = M5_PORT_COL[port]
    hc = 8.0 if cid in M5_TERMINAL else H
    zc = 4.0
    holes = D == 24 and W >= 32
    lines = [title,
             "# W9 review: Grove socket on the +X end face with the port colour (A red, B black, C blue), 2.0 mm pin pitch; two 5 mm LEGO holes (ADC and Relay size drawings: 16 mm apart, 12 mm from the connector end).",
             "import kit", "kit.start()", "P = kit.palette()", f"W, D, H = {W:g}, {D:g}, {hc:g}",
             'case = kit.box("case", W, D, H, 0, 0, 0, P["white"], 0.8)']
    if holes:
        lines += ["kit.drill(case, 2.5, W / 2 - 12.0, 8.0)", "kit.drill(case, 2.5, W / 2 - 12.0, -8.0)",
                  'kit.torus("lego_ring", 3.0, 0.15, W / 2 - 12.0, 8.0, H, P["tin"])' if False else "# (holes only)"]
    lines.append(tops)
    npin = len(eval(pins))
    yc = -3.0 + (npin - 1)
    gw = max(10.0, 2.0 * npin + 2.0)
    lines += [f'kit.box("grove", 1.2, {gw}, 5.2, W / 2 + 0.6, {yc}, {zc - 2.6}, kit.mat("grove_{pname}", {pcol}, 0, .5), 0.2)',
              f'kit.box("grove_opening", 0.3, {gw - 2.0}, 3.4, W / 2 + 1.25, {yc}, {zc - 1.7}, P["ic"], 0.05)',
              f'kit.part_anchor("connector", W / 2 + 1.2, {yc}, {zc})', f"PINS = {pins}", "for i, pid in enumerate(PINS):",
              "    y = -3.0 + 2.0 * i",
              f'    kit.cyl("pin%d" % i, 0.3, 1.0, W / 2 + 1.0, y, {zc}, P["gold"], 12, axis="X")',
              f"    kit.pin_anchor(pid, W / 2 + 1.6, y, {zc})"]
    extra = ""
    n = M5_TERMINAL.get(cid)
    if n:
        w = {2: 7.9, 4: 15.8}[n]
        lines.append(f'kit.box("terminal", 8.5, {w}, 6.2, -W / 2 + 4.25, 0, 4.0, kit.mat("m5_orange", (0.95, 0.4, 0.05), 0, .5), 0.2)')
        extra = f" The orange {n}-pole HT3.96 terminal block at the far end (docs drawing for ADC, product photos for DAC and CAN; height 10.2 mm is the docs overall height, the case itself 8 mm) is drawn."
    if cid == "m5-earth":
        lines += ['for _s in (-1, 1):', '    kit.box("prong", 40.0, 3.0, 0.8, -W / 2 - 20.0, _s * 4.5, 3.0, P["gold"], 0.1)']
        extra = " The two gold soil prongs (about 40 mm long, 3 mm wide, 9 mm apart) are drawn from the product photo; their size is by eye."
    lines.append("kit.export()")
    p.write_text("\n".join(lines) + "\n", encoding="utf-8")
    _notes(cid, f"Connector and mounting redone from the M5Stack docs size drawings (Unit ADC and Unit Relay): the HY2.0-4P Grove socket opens on the end face (housing 10 mm wide, 5.2 mm high), here in the {pname} "
                f"of {port} as in the docs product images, with the four pins on the 2.0 mm pitch of the connector; pin anchors sit in the socket opening, in the same black/red/yellow/white order as before. "
                + ("Two 5 mm LEGO holes 16 mm apart and 12 mm from the connector end are cut through the case (read on the ADC and Relay drawings; assumed the same on every 24 mm wide Unit of 32 mm or more). " if holes else "")
                + "Case corners are rounded roughly; heights of the parts on top are still by eye." + extra)



# ------------------------------------------------------------------ Seeed Grove modules (shared grove_build() of batch_seeed_1..4)
def _grove_outline():
    """20 x 20 mm Grove board from Seeed's Grove_System wiki drawing (20_20dip.png), rotated so the socket is on the bottom edge:
    R0.8 corners, two R2.0 ears around the 2.2 mm holes on the left and right edges, a 1.7 mm radius notch in the middle of the top edge."""
    import math
    pts = []

    def arc(cx, cy, r, a0, a1, n):
        for k in range(n + 1):
            a = math.radians(a0 + (a1 - a0) * k / n)
            pts.append((round(cx + r * math.cos(a), 3), round(cy + r * math.sin(a), 3)))
    ya = math.sqrt(2.0 ** 2 - 0.5 ** 2)
    ea = math.degrees(math.atan2(ya, 0.5))                      # 75.5 deg
    arc(-9.2, -9.2, 0.8, 180, 270, 4)
    arc(9.2, -9.2, 0.8, 270, 360, 4)
    arc(10.5, 0.0, 2.0, -(180 - ea), 180 - ea, 18)
    arc(9.2, 9.2, 0.8, 0, 90, 4)
    arc(0.0, 10.0, 1.7, 0, -180, 12)
    arc(-9.2, 9.2, 0.8, 90, 180, 4)
    arc(-10.5, 0.0, 2.0, ea, 360 - ea, 18)
    return pts


def _grove_outline_20x40():
    """20 x 40 mm Grove board from Seeed's Grove_System drawing 40_40dip.png (the 40.0 x 20.0 module, socket at the short end), rotated so the socket is at the bottom:
    R0.8 corners, R2.0 ears round 2.2 mm holes on the left and right edges (y = -10) and at the middle of the top edge, 1.7 mm radius notches in the left and right edges at y = +10.2."""
    import math
    pts = []

    def arc(cx, cy, r, a0, a1, n):
        for k in range(n + 1):
            a = math.radians(a0 + (a1 - a0) * k / n)
            pts.append((round(cx + r * math.cos(a), 3), round(cy + r * math.sin(a), 3)))
    ya = math.sqrt(2.0 ** 2 - 0.5 ** 2)
    ea = math.degrees(math.atan2(ya, 0.5))              # 75.5 deg: ear on a vertical edge
    eb = math.degrees(math.atan2(0.5, ya))              # 14.5 deg: ear on a horizontal edge
    arc(-9.2, -19.2, 0.8, 180, 270, 4)
    arc(9.2, -19.2, 0.8, 270, 360, 4)
    arc(10.5, -10.0, 2.0, -(180 - ea), 180 - ea, 18)
    arc(10.0, 10.2, 1.7, 270, 90, 12)
    arc(9.2, 19.2, 0.8, 0, 90, 4)
    arc(0.0, 20.5, 2.0, -eb, 180 + eb, 18)
    arc(-9.2, 19.2, 0.8, 90, 180, 4)
    arc(-10.0, 10.2, 1.7, 90, -90, 12)
    arc(-10.5, -10.0, 2.0, ea, 360 - ea, 18)
    return pts


def _seeed_grove(cid):
    import re
    p = R / cid / "build.py"
    t = p.read_text(encoding="utf-8")
    if "# W9" in t or 'kit.box("grove_housing", 8.4, 4.4, 4.2' not in t:
        return
    m = re.search(r'kit\.box\("grove_housing", 8\.4, 4\.4, 4\.2, 0, (-?[\d.]+), BT, P\["white"\], 0\.2\)', t)
    y0 = float(m.group(1))
    y = round(y0 + 0.7, 3)
    t = t.replace(m.group(0), f'kit.box("grove_housing", 10.0, 5.0, 6.0, 0, {y}, BT, P["white"], 0.2)')
    t = re.sub(r'kit\.box\("grove_pin", 0\.5, 0\.5, 4\.0, (-?[\d.]+), -?[\d.]+, BT \+ 0\.2, P\["gold"\], 0\.05\)',
               lambda q: f'kit.box("grove_pin", 0.6, 0.6, 6.2, {q.group(1)}, {y}, BT, P["gold"], 0.05)', t)
    t = re.sub(r'kit\.pin_anchor\("(\w+)", (-?[\d.]+), -?[\d.]+, BT \+ 1\.0\)',
               lambda q: f'kit.pin_anchor("{q.group(1)}", {q.group(2)}, {y}, BT + 6.4)', t)
    shape = ""
    mm = re.search(r'kit\.box\("pcb", 20\.0, 20\.0, BT, 0, 0, 0, (kit\.mat\([^\n]*?\)), 0\.0\)', t)
    if mm and abs(y0 + 7.0) < 1e-6:
        t = t.replace(mm.group(0), f'pcb = kit.outline_board("pcb", {_grove_outline()!r}, BT, {mm.group(1)})\nkit.drill(pcb, 1.1, -10.5, 0.0)\nkit.drill(pcb, 1.1, 10.5, 0.0)')
        shape = ("The 20 x 20 mm board now has Seeed's Grove outline: R0.8 corners, two R2.0 ears around 2.2 mm mounting holes (left and right edge, as the drawing rotated to put the socket at the bottom) "
                 "and the 1.7 mm radius notch on the opposite edge from the socket. ")
    m2 = re.search(r'kit\.box\("pcb", 20\.0, 40\.0, BT, 0, 0, 0, (kit\.mat\([^\n]*?\)), 0\.0\)', t)
    if m2 and abs(y0 + 17.0) < 1e-6:
        t = t.replace(m2.group(0), f'pcb = kit.outline_board("pcb", {_grove_outline_20x40()!r}, BT, {m2.group(1)})\nkit.drill(pcb, 1.1, -10.5, -10.0)\nkit.drill(pcb, 1.1, 10.5, -10.0)\nkit.drill(pcb, 1.1, 0.0, 20.5)')
        shape = ("The 20 x 40 mm board has Seeed's Grove outline from the 40.0 x 20.0 mm drawing rotated to put the socket at the bottom: R0.8 corners, three R2.0 ears round 2.2 mm holes and two 1.7 mm notches. ")
    t = t.replace("kit.export()", "# W9 review: Grove socket and outline from Seeed's Grove_System wiki drawings\nkit.export()", 1)
    p.write_text(t, encoding="utf-8")
    _notes(cid, shape + "The HY2.0-4P Grove socket is now 10.0 x 5.0 mm (the drawing's 10.0 and 5.0 dimensions), 1.2 mm in from the board edge, top-entry with the four pins on a 2.0 mm pitch along the socket; its 6.0 mm height "
                "is a typical HY2.0-4P value (the drawing's side view is not dimensioned for it). The pin anchors, in the same order as before, now sit on top of the socket pins instead of beyond the board edge. "
                "Outline and socket come from the Grove_System drawing of the 20 x 20 mm DIP module; boards of other sizes keep their earlier outlines.")



@fix("arduino-mega-2560")
def _mega(cid):
    import math
    import re
    import w9_mega_data as md
    p = R / cid / "build.py"
    t = p.read_text(encoding="utf-8")
    if "# W9" in t:
        return
    OX, OY = 49.1, 26.35                                   # corner frame -> centre frame of the first model (kept so every measured part stays put)
    pads = [(n, x, y) for n, lst in md.HEADERS.items() for x, y in lst]
    m = re.search(r"for pid, x, y in (\[.*?\]):", t, re.S)
    pins = eval(m.group(1))
    pairs = sorted(((math.hypot(px - (x + OX), py - (y + OY)), i, k) for i, (_, x, y) in enumerate(pins) for k, (_, px, py) in enumerate(pads)))
    got, used = {}, set()
    for dd, i, k in pairs:
        if i not in got and k not in used and dd < 1.5:
            got[i] = k
            used.add(k)
    assert len(got) == len(pins), (len(got), len(pins))
    new = [(pid, round(pads[got[i]][1] - OX, 2), round(pads[got[i]][2] - OY, 2)) for i, (pid, x, y) in enumerate(pins)]
    t = t.replace(m.group(1), repr(new))
    # shield-header housings: one box per official header (JP6 top-left, COMMUNICATION, XIO ...) built from the pad bounding boxes
    hm = re.search(r"for cx, cy, hw, hh in (\[.*?\]):", t, re.S)
    boxes = []
    for n, lst in md.HEADERS.items():
        if n in ("JP6", "PWML", "COMMUNICATION", "ADCL", "ADCH", "POWER", "XIO"):
            xs = [q[0] for q in lst]
            ys = [q[1] for q in lst]
            boxes.append((round((min(xs) + max(xs)) / 2 - OX, 2), round((min(ys) + max(ys)) / 2 - OY, 2), round(max(xs) - min(xs) + 2.54, 2), round(max(ys) - min(ys) + 2.54, 2)))
    t = t.replace(hm.group(1), repr(boxes))
    t = t.replace("W, H = 98.2, 52.7\nOX, OY = W / 2, H / 2\n", f"W, H = 101.6, 53.34\nOX, OY = {OX}, {OY}   # W9: corner frame of the first model kept; the outline below is the official 101.6 x 53.34 mm\n")
    old = 'board = kit.box("pcb", W, H, BT, 0, 0, 0, P["pcb_teal"])'
    assert old in t
    outline = [(round(x - OX, 3), round(y - OY, 3)) for x, y in md.OUTLINE]
    t = t.replace(old, f'board = kit.outline_board("pcb", {outline!r}, BT, P["pcb_teal"])')
    t = re.sub(r"for hx, hy in \[\(15\.2, 50\.4\).*?\]:", "for hx, hy in " + repr(md.HOLES) + ":", t, count=1, flags=re.S)
    t = t.replace("kit.export()", "# W9 review: official Arduino Eagle outline, holes and header pads\nkit.export()", 1)
    p.write_text(t, encoding="utf-8")
    _notes(cid, "Outline, the six 3.2 mm holes and every header pad now come from Arduino's own reference-design Eagle file (Arduino_MEGA_2560-Rev3.brd, arduino-mega2560_R3-reference-design.zip, read with tools/eagle.py; data in "
                "tools/gen/w9_mega_data.py): the board is 101.6 x 53.34 mm with the chamfered corners of the Eagle outline (the first model measured 98.2 x 52.7 mm off the datasheet drawing). The 86 header pin anchors were snapped "
                "one-to-one to the nearest official pad (all within 1.5 mm of the earlier measured position, mean 0.7 mm) and the shield-header housings rebuilt from the official header groups. Chips, USB, DC jack, "
                "reset button and crystal keep their earlier measured positions (about 0.5 mm) and are not taken from the Eagle file.")


# ------------------------------------------------------------------ SparkFun boards: big parts from the Eagle package outlines (layers 21/51) plus datasheet heights
# Footprints (centre x, y and size, board-centre frame) were read with tools/eaglebig.py from SparkFun's own Eagle files:
# Qwiic_Single_Relay.brd (product 15093: K1 RELAY_G5LE, J5 SCREWTERMINAL-5MM-3), Qwiic Joystick.brd (15168: S1 JOYSTICK),
# Qwiic_OLED_Breakout_v11 (14532: OLED1 OLED-0.66-64X48, on the bottom layer). The files are the ones the SparkFun generators already read.
@fix("sparkfun-qwiic-relay")
def _sf_relay(cid):
    patch(cid, [], "The Omron G5LE relay (footprint 16.51 x 22.5 mm from the Eagle package RELAY_G5LE, body height 19.0 mm max from the G5LE data sheet, Dimensions page: 22.5 x 16.5 x 19.0 mm) and the 3-pole 5 mm "
          "screw terminal (footprint 17.4 x 7.5 mm from the Eagle package SCREWTERMINAL-5MM-3; its 10 mm height is a typical value, not from a drawing) are added; the first model had neither.",
          append='kit.box("relay_g5le", 16.51, 22.5, 19.0, 0.0, -3.35, 1.6, kit.mat("relay_black", (0.02, 0.02, 0.025), 0, .4), 0.3)\n'
                 'kit.box("terminal_5mm", 17.4, 7.5, 10.0, 0.08, -18.86, 1.6, kit.mat("term_blue", (0.05, 0.25, 0.75), 0, .5), 0.2)\n')


@fix("sparkfun-qwiic-joystick")
def _sf_joy(cid):
    patch(cid, [], "The thumbstick is added: gimbal footprint 25.4 x 26.67 mm from the Eagle package JOYSTICK. Its heights (9 mm base, stick to about 20 mm above the board) are NOT in the Eagle file or the Qwiic Joystick schematic "
          "PDF and the thumbstick has no dimensioned drawing among the sources I could fetch, so they are typical values.",
          append='kit.box("thumbstick_base", 25.4, 26.67, 9.0, 0.0, -12.06, 1.6, kit.mat("stick_black", (0.02, 0.02, 0.025), 0, .5), 0.4)\n'
                 'kit.cyl("thumbstick_stem", 3.0, 9.0, 0.0, -12.06, 10.6, kit.palette()["ic"], 24)\n'
                 'kit.cyl("thumbstick_cap", 6.5, 2.5, 0.0, -12.06, 19.6, kit.palette()["ic"], 32)\n')


@fix("sparkfun-micro-oled-qwiic")
def _sf_oled(cid):
    patch(cid, [], "The 0.66 inch 64 x 48 OLED module is added on the back of the board (the Eagle file puts it on the bottom layer): footprint 18.5 x 20.3 mm from the Eagle package OLED-0.66-64X48; "
          "its 1.2 mm glass thickness is a typical value (as used for the other OLED models here), not from a drawing.",
          append='kit.box("oled_module", 18.5, 20.3, 1.2, 0.09, -4.57, -1.2, kit.mat("oled_glass_back", (0.03, 0.04, 0.07), 0, .2), 0.1)\n')


@fix("sparkfun-qwiic-scale")
def _sf_scale(cid):
    patch(cid, [], "The green 4-pole screw/spring terminal of the product photo is added over the two rows of four through-hole pads of the Eagle file (pad pitch 2.54 mm, rows 5.08 mm apart): body typed from that pad pattern "
          "(4 x 2.54 = 10.16 mm wide, 7.62 mm deep). The photo's block looks wider than the pads allow, so the size may be small; its 8.0 mm height is a typical value, not from a drawing.",
          append='kit.box("terminal_4p", 10.16, 7.62, 8.0, -1.524, 8.0, 1.6, kit.mat("term_green", (0.1, 0.6, 0.25), 0, .5), 0.2)\n')


@fix("sparkfun-qwiic-twist")
def _sf_twist(cid):
    patch(cid, [], "The RGB rotary encoder (Bourns PEL12T family) is added with its shaft up, as in the SparkFun product photo (the Eagle file puts the part on the bottom layer, which I could not reconcile with that photo): "
          "12 x 12 mm body, 7.0 mm thick (the 7.0 mm dimension of the PEL12T drawing, assumed to be the body), M9 bushing 7.5 mm long and 6.0 mm shaft (both from the PEL12T data sheet), shaft end 25.0 mm above the board "
          "(the 'Height 0.984in (25mm)' line of the SparkFun product page). Placed on the Eagle footprint centre (0.25, 0).",
          append='kit.box("encoder_body", 12.0, 12.0, 7.0, 0.25, 0.0, 1.6, kit.mat("encoder_metal", (0.72, 0.73, 0.75), 1, .4), 0.3)\n'
                 'kit.cyl("encoder_bushing", 4.5, 7.5, 0.25, 0.0, 8.6, kit.mat("encoder_metal", (0.72, 0.73, 0.75), 1, .4), 32)\n'
                 'kit.cyl("encoder_shaft", 3.0, 10.5, 0.25, 0.0, 16.1, kit.mat("shaft_clear", (0.8, 0.82, 0.85), 0, .3), 32)\n')


@fix("sparkfun-qwiic-keypad")
def _sf_keypad(cid):
    patch(cid, [], "This model is the Qwiic Keypad PCB only. The 12-button keypad that the product photo shows soldered to it is a separate part, and I found no dimensions for it, so it is not drawn.")


@fix("sparkfun-soil-moisture")
def _sf_soil(cid):
    pts = [(5.08, -1.0), (5.08, 0.0), (7.62, 7.62), (7.62, 44.45), (8.89, 45.72), (13.97, 45.72), (15.24, 44.45), (15.24, 7.62), (17.78, 0.0), (17.78, -1.0)]
    left = [(-1.0, -1.0), (-1.0, 7.62), (0.0, 7.62), (2.54, 0.0), (2.54, -1.0)]
    right = [(20.32, -1.0), (20.32, 0.0), (22.86, 7.62), (23.86, 7.62), (23.86, -1.0)]
    def c(poly):
        return [(round(x - 11.43, 3), round(y - 30.48, 3)) for x, y in poly]
    code = (f'_cuts = {[c(pts), c(left), c(right)]!r}\n'
            'pcb = kit.bpy.data.objects["pcb"]\n'
            'for _poly in _cuts:\n'
            '    _o = kit.outline_board("slot_cut", _poly[::-1], 10.0, pcb.data.materials[0])\n'
            '    _o.location.z = -4.0\n'
            '    _m = pcb.modifiers.new("s", "BOOLEAN")\n'
            '    _m.object = _o\n'
            '    _m.operation = "DIFFERENCE"\n'
            '    kit.bpy.context.view_layer.objects.active = pcb\n'
            '    kit.bpy.ops.object.modifier_apply(modifier="s")\n'
            '    kit.bpy.data.objects.remove(_o)\n')
    patch(cid, [], "The board outline now follows the Eagle file's dimension layer (SparkFun product 13322): 22.86 x 60.96 mm with the 7.62 mm wide U-slot between the two prongs (open at the bottom, rounded top at y = 45.72 mm) and the chamfered "
          "prong tips. The two top corners are left square instead of rounded (R2.54).", append=code)


@fix("sparkfun-sam-m8q-gnss")
def _sf_sam(cid):
    patch(cid, [], "The module is drawn as the beige ceramic patch antenna of the product photo: 15.5 x 15.5 x 6.3 mm from the u-blox SAM-M8Q data sheet (UBX-16012619 R07, front page and section 1), placed on the module's Eagle pads.",
          append='_u = [e for e in g["smd"] if e["name"] == "U1"][0]\n'
                 '_ux = sum(p["x"] for p in _u["pads"]) / len(_u["pads"])\n'
                 '_uy = sum(p["y"] for p in _u["pads"]) / len(_u["pads"])\n'
                 'kit.box("sam_patch", 15.5, 15.5, 6.3, _ux, _uy, 1.6, kit.mat("patch_beige", (0.78, 0.70, 0.52), 0, .5), 0.3)\n')


@fix("sparkfun-sound-detector")
def _sf_sound(cid):
    patch(cid, [], "The electret capsule (typical 9.7 mm x 6.5 mm can, not from the Eagle file) is added over the two capsule solder pads at x = -14.51 mm, as in the SparkFun product photo; the Eagle file holds only the PCB.",
          append='kit.cyl("electret_can", 4.85, 6.5, -12.4, 0.0, 1.6, kit.mat("steel_can", (0.72, 0.73, 0.75), 1, .35), 40)\n'
                 'kit.cyl("electret_mesh", 4.2, 0.1, -12.4, 0.0, 8.1, kit.palette()["ic"], 40)\n')


@fix("waveshare-pico-lcd-1-44")
def _pico_lcd144(cid):
    old = ['kit.box("key0", 2.4, 2.4, 1.2, -8.0, -18.0, BT, P["steel"], 0.2)\n', 'kit.box("key1", 2.4, 2.4, 1.2, -4.0, -18.0, BT, P["steel"], 0.2)\n',
           'kit.box("key2", 2.4, 2.4, 1.2, 4.0, -18.0, BT, P["steel"], 0.2)\n', 'kit.box("key3", 2.4, 2.4, 1.2, 8.0, -18.0, BT, P["steel"], 0.2)\n']
    patch(cid, [('kit.box("lcd_glass", 25.5, 26.5, 1.4, 0, 8.0, BT,', 'kit.box("lcd_glass", 25.5, 26.5, 1.4, 0, -4.2, BT,'), ('kit.part_anchor("lcd", 0, 8.0, 3.2)', 'kit.part_anchor("lcd", 0, -4.2, 3.2)'),
                ('kit.part_anchor("keys", 0, -18.0, 2.8)', 'kit.part_anchor("keys", 0, 21.8, 3.0)')] + [(o, "") for o in old],
          "The four buttons KEY0-KEY3 are moved to the end of the board in a column and the LCD centred, as in the Waveshare wiki photo (about 5.9 px per mm, good to about 1 mm; the order of the keys along the short axis follows the photo, "
          "its up-down direction is assumed). The first model had the keys next to the connector end and the glass 12 mm off centre.",
          append=_tactb("key3", 10.3, 21.8) + _tactb("key2", 4.0, 21.8) + _tactb("key1", -3.5, 21.8) + _tactb("key0", -11.5, 21.8))


# ------------------------------------------------------------------ Waveshare HATs: connectors seen in the product photos
def _db9(nm, x, y):
    return (f'kit.box("{nm}", 12.5, 30.8, 12.5, {x}, {y}, BT, kit.mat("db9_shell", (0.72, 0.73, 0.75), 1, .35), 0.3)\n'
            f'kit.box("{nm}_face", 11.5, 22.8, 8.0, {x}, {y}, BT + 1.0, P["ic"], 0.1)')


@fix("waveshare-2ch-rs232-hat")
def _hat_rs232(cid):
    patch(cid, [('kit.box("rs232_port", 16.0, 12.0, 12.0, 20.0, -10.0, BT, P["plastic"], 0.2)', _db9("rs232_port", 26.0, -8.0) + "\n" + _db9("rs232_port_2", -26.0, -8.0))],
          "The product photo shows two D-sub 9 connectors, one per channel; the first model drew one 16 x 12 mm block. Each is drawn as a standard D-sub shell (30.8 mm flange length, 12.5 mm deep, about 12.5 mm high, "
          "typical connector-standard sizes) on opposite short edges; the photo is oblique, so their exact edge and position are approximate. The existing rs232_port part anchor stays on the first connector.")


def _hat_jumpers(terminals):
    yel = 'kit.mat("jumper_yellow", (0.9, 0.7, 0.05), 0, .5)'
    code = "".join(f'kit.box("jumper_{k}", 2.6, 7.6, 2.5, {tx - 7.0}, {ty}, BT, {yel}, 0.1)\n' for k, (tx, ty) in enumerate(terminals))
    code += f'kit.box("header_strip", 2.54, 25.4, 2.5, -29.0, -6.0, BT, {yel}, 0.1)\n'
    return code


@fix("waveshare-servo-driver-hat")
def _hat_servo(cid):
    patch(cid, [], "Checked against the Waveshare product photo: the 16 channels x 3 pins (signal, V+, GND) are right. The real header is four groups of four channels with gaps (the model draws one continuous 16-column block), "
          "and the photo also shows a green 2-pole external power terminal that is not drawn; both left as they were because the photo is oblique and the wiki gives no dimension for them.")


@fix("waveshare-rtc-watchdog-hat")
def _hat_rtc(cid):
    patch(cid, [('kit.box("battery_holder", 20.0, 10.0, 4.0, 14.0, -6.0, BT, P["plastic"], 0.2)', 'kit.cyl("battery_holder", 7.5, 4.0, -23.3, 0.5, BT, kit.mat("cell_holder", (0.45, 0.33, 0.2), 0, .5), 40)\nkit.box("usb_c", 8.94, 7.35, 3.2, 11.7, -12.5, BT, P["steel"], 0.5)'),
                ('kit.part_anchor("battery_holder", 14.0, -6.0, 5.6)', 'kit.part_anchor("battery_holder", -23.3, 0.5, BT + 4.0)')],
          "The photo shows a round CR1220 coin-cell holder at the left and a USB-C receptacle on the long edge opposite the GPIO header: the holder is a 15 mm round body (typical CR1220 holder size, not from a drawing; the first "
          "model had a 20 x 10 mm box at the other end) and the USB-C uses the standard 8.94 x 7.35 x 3.2 mm receptacle outline. Positions are measured on the oblique photo to about 3 mm. The USB-C is not a listed part, so it has no anchor.")


@fix("waveshare-power-management-hat")
def _hat_pm(cid):
    patch(cid, [], "A round CR1220-style coin-cell holder (15 mm, typical size) and a yellow 3-pin jumper header are added near the middle of the board as in the Waveshare photo (positions about 5 mm, the photo is oblique). "
          "The AA battery case in the photo is a separate accessory and is not modelled. The ATmega328P, PH connector and USB connector keep their earlier by-eye boxes.",
          append='kit.cyl("coin_cell_holder", 7.5, 4.0, -1.6, -5.0, 1.6, kit.mat("cell_holder", (0.45, 0.33, 0.2), 0, .5), 40)\n'
                 'kit.box("jumper_3pin", 7.6, 2.5, 2.5, 14.0, 6.0, 1.6, kit.mat("jumper_yellow", (0.9, 0.7, 0.05), 0, .5), 0.1)\n')


@fix("waveshare-stepper-motor-hat")
def _hat_stepper(cid):
    patch(cid, [('kit.box("motor_terminal", 14.0, 6.0, 8.0, 22.0, 6.0, BT, P["plastic"], 0.2)', 'kit.box("motor_terminal", 8.0, 44.0, 10.0, -27.0, 1.0, BT, P["green"], 0.2)'),
                ('kit.part_anchor("motor_terminal", 22.0, 6.0, 9.6)', 'kit.part_anchor("motor_terminal", -27.0, 1.0, 11.6)')],
          "From the Waveshare product photo: the 10-pole motor terminal strip runs along the short left edge (about 44 mm long measured on the oblique photo, 8 mm deep and 10 mm high typical for a PCB screw terminal), two white 4-pin "
          "JST XH connectors (standard B4B-XH-A housing 12.4 x 5.75 x 7.0 mm) sit on the bottom edge and the black DC jack (standard DC-005 size 9 x 14 x 11 mm) at the lower right; positions about 3 mm. "
          "The first model had a single 14 x 6 mm terminal.",
          append='kit.box("jst_xh_1", 12.4, 5.75, 7.0, -18.7, -24.5, 1.6, P["white"], 0.2)\n'
                 'kit.box("jst_xh_2", 12.4, 5.75, 7.0, -6.0, -24.5, 1.6, P["white"], 0.2)\n'
                 'kit.box("dc_jack", 9.0, 14.0, 11.0, 10.0, -21.0, 1.6, P["ic"], 0.3)\n')


@fix("waveshare-2ch-can-hat")
def _hat_can(cid):
    patch(cid, [], "Yellow 3-pin jumper headers beside each CAN terminal (the termination jumpers) and a yellow 1 x 10 header strip on the left edge are added as seen in the Waveshare product photo; "
          "2.54 mm pitch parts, positions by eye from an oblique photo (about 3 mm), heights typical.", append=_hat_jumpers([(24.0, -6.0), (24.0, -18.0)]))
    _wsterm(cid, force=True)


@fix("waveshare-2ch-can-fd-hat")
def _hat_canfd(cid):
    patch(cid, [], "Yellow 3-pin jumper headers beside each CAN terminal and a yellow 1 x 10 header strip on the left edge are added as seen in the Waveshare product photo; "
          "2.54 mm pitch parts, positions by eye from an oblique photo (about 3 mm), heights typical.", append=_hat_jumpers([(22.0, -6.0), (22.0, -18.0)]))
    _wsterm(cid, force=True)

def apply(cid):
    if cid.startswith('m5-'):
        _m5(cid)
    elif cid.startswith('seeed-grove-') and cid not in FIXES:
        _seeed_grove(cid)
    elif cid in FIXES:
        FIXES[cid](cid)
