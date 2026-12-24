"""Batch: SparkFun breakouts (part 4, sparkfun2 group).

    python batch_sparkfun_4.py <folder with <product id>.brd files>

Geometry and labels come from SparkFun's Eagle files (<id>.brd); pinouts and specs come from the hookup
guides on learn.sparkfun.com, read before writing each entry. Shared helpers come from batch_sparkfun_1.py.
"""
import sys

from common import S, pin, part, emit, UNO          # noqa: F401
from batch_sparkfun_1 import board, STD, norm       # noqa: F401

SRC = sys.argv[1] if len(sys.argv) > 1 else "."
CDN = "https://cdn.sparkfun.com/"
LEARN = "https://learn.sparkfun.com/tutorials/"


# ---------------------------------------------------------------- 1. Qwiic Fuel Gauge, MAX17048
FG_PINS = {
    "3V3": ("power", "VCC: the board's logic supply, separate from the battery input. Typically 3.3 V; the guide gives a 5.5 V maximum.", {"accepts": [3.0, 5.5]}),
    "SDA": ("io", "I2C data. The board has 2.2 kOhm pull-ups on SDA and SCL (Eagle file parts R1 and R2)."),
    "SCL": ("sig_in", "I2C clock. The board has 2.2 kOhm pull-ups on SDA and SCL (Eagle file parts R1 and R2)."),
    "ALERT": ("sig_out", "Alert output, active low. The guide says it goes low when the charge drops below the level you set (the guide calls this pin ALT)."),
}

board("sparkfun-qwiic-fuel-gauge-max17048", 17715, None, "Qwiic_Fuel_Gauge_-_MAX17048.zip (.brd id 17715)", "Qwiic fuel gauge, MAX17048 (SparkFun)", "MAX17048",
      "Measures a single-cell LiPo battery's voltage and estimates how full it is, over I2C with Qwiic connectors. Use it to show battery level on a project.",
      [["Chip", "MAX17048 fuel gauge (guide covers the MAX1704x family)"], ["Battery", "single-cell LiPo, 2-pin JST (guide)"],
       ["VCC", "typically 3.3 V, 5.5 V maximum (guide)"], ["I2C address", "0x36 (guide)"], ["Board", "31.75 x 31.75 mm"]],
      ["VCC is the board's logic supply, not the battery input. Power it from 3.3 V, and do not exceed the 5.5 V maximum (guide).",
       "The battery connects to the 2-pin JST connector. Connect the battery before you read a state of charge (guide).",
       "The ALERT pin is active low. Use it as an input interrupt rather than polling the chip (guide)."],
      [("J3", ["GND", "=3V3@VCC", "SDA", "SCL", "ALERT"])], FG_PINS,
      src_dir=SRC, eagle_zip="https://cdn.sparkfun.com/assets/4/a/d/3/6/Qwiic_Fuel_Gauge_-_MAX17048.zip",
      guide=LEARN + "lipo-fuel-gauge-max1704x-hookup-guide/all", accepts=(3.0, 5.5), logic_v=3.3, drives=3.3,
      expect="Expect 0x36 (guide: the MAX1704x family's 7-bit address).",
      wiring=[dict(pin="VCC", to=f"{UNO}:3V3"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="SDA", to=f"{UNO}:SDA"), dict(pin="SCL", to=f"{UNO}:SCL")],
      chip_text="The MAX17048 fuel gauge: it measures the cell voltage and estimates its state of charge (guide).",
      note="The header pads are labelled from the Eagle file. The guide's ALT label is the ALERT pad here.")
