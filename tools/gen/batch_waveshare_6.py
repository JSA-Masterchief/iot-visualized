"""Batch: Waveshare e-Paper modules, part 2 (round 15, group waveshare3, second run). Same sources and modelling as batch_waveshare_5.py.

    python tools/gen/batch_waveshare_6.py      (from the repo root; writes components/<id>/)
"""
import json
from pathlib import Path
from ws_common import epaper

P = json.loads(Path(__file__).with_name("ws_epd_params.json").read_text(encoding="utf-8"))

epaper("waveshare-2-9-epaper-module-g", "2.9", "G", "2.9inch_e-Paper_Module_(G)_Manual", P["2-9g"], board=(66.89, 29.05), disp=(66.9, 29.06))
epaper("waveshare-2-9-epaper-hat-d", "2.9", "D", "2.9inch_e-Paper_HAT_(D)_Manual", P["2-9d"], pwr=True, kind="HAT")
epaper("waveshare-3-7-epaper-hat", "3.7", "", "3.7inch_e-Paper_HAT_Manual", P["3-7"], kind="HAT")
epaper("waveshare-4-2-epaper-module", "4.2", "", "4.2inch_e-Paper_Module_Manual", P["4-2"])
epaper("waveshare-4-2-epaper-module-b", "4.2", "B", "4.2inch_e-Paper_Module_(B)_Manual", P["4-2b"])
epaper("waveshare-4-2-epaper-module-c", "4.2", "C", "4.2inch_e-Paper_Module_(C)_Manual", P["4-2c"])
epaper("waveshare-5-65-epaper-module-f", "5.65", "F", "5.65inch_e-Paper_Module_(F)_Manual", P["5-65f"])
epaper("waveshare-5-83-epaper-hat", "5.83", "", "5.83inch_e-Paper_HAT_Manual", P["5-83"], pwr=True, kind="HAT")
epaper("waveshare-7-3-epaper-hat-f", "7.3", "F", "7.3inch_e-Paper_HAT_(F)_Manual", P["7-3f"], kind="HAT")
epaper("waveshare-7-5-epaper-hat-b", "7.5", "B", "7.5inch_e-Paper_HAT_(B)_Manual", P["7-5b"], pwr=True, kind="HAT")
