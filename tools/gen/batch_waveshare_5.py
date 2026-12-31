"""Batch: Waveshare e-Paper modules, part 1 (round 15, group waveshare3, second run).

Each module's wiki "Manual" page (waveshare.com/wiki/<name>_Manual) gives the Parameters table (sizes, voltage, interface,
resolution, colours, refresh) and the Raspberry Pi / Arduino UNO pin tables with the 8-pin cable order
VCC GND DIN CLK CS DC RST BUSY (some add PWR). Pin numbers are not printed on the cable, so the pins are drawn in the wiki's
order at 2.54 mm pitch (a model choice).

    python tools/gen/batch_waveshare_5.py      (from the repo root; writes components/<id>/)
"""
import json
from pathlib import Path
from ws_common import epaper

P = json.loads(Path(__file__).with_name("ws_epd_params.json").read_text(encoding="utf-8"))

epaper("waveshare-1-02-epaper-module", "1.02", "", "1.02inch_e-Paper_Module_Manual", P["1-02"])
epaper("waveshare-1-54-epaper-module", "1.54", "", "1.54inch_e-Paper_Module_Manual", P["1-54"])
epaper("waveshare-1-54-epaper-module-b", "1.54", "B", "1.54inch_e-Paper_Module_(B)_Manual", P["1-54b"])
epaper("waveshare-1-54-epaper-module-g", "1.54", "G", "1.54inch_e-Paper_Module_(G)_Manual", P["1-54g"])
epaper("waveshare-1-64-epaper-module-g", "1.64", "G", "1.64inch_e-Paper_Module_(G)_Manual", P["1-64g"])
epaper("waveshare-2-13-epaper-hat-b", "2.13", "B", "2.13inch_e-Paper_HAT_(B)_Manual", P["2-13b"], kind="HAT")
epaper("waveshare-2-36-epaper-module-g", "2.36", "G", "2.36inch_e-Paper_Module_(G)_Manual", P["2-36g"])
epaper("waveshare-2-66-epaper-module", "2.66", "", "2.66inch_e-Paper_Module_Manual", P["2-66"])
epaper("waveshare-2-66-epaper-module-b", "2.66", "B", "2.66inch_e-Paper_Module_(B)_Manual", P["2-66b"])
epaper("waveshare-2-9-epaper-module", "2.9", "", "2.9inch_e-Paper_Module_Manual", P["2-9"])
epaper("waveshare-2-9-epaper-module-b", "2.9", "B", "2.9inch_e-Paper_Module_(B)_Manual", P["2-9b"])
