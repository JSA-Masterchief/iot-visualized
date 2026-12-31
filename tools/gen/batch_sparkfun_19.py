"""Batch: SparkFun breakout boards, part 12 (sparkfun4 group, third run, round 15): Si4703 FM tuner evaluation board, RFM69HCW 915 MHz breakout.

    python batch_sparkfun_19.py <folder with <product id>.brd files>

Same method as batch_sparkfun_16.py.
"""
from batch_sparkfun_7 import bd, gh, EG, LEARN, CDN, RAWGH, Q33  # noqa: F401
from common import UNO

EG.update({
    12938: ("Si4703_FM_Tuner_Evaluation_Board", "d808bf51aa02e704b42cf8146d7121a2414fdada", "Hardware/SparkFun_Si4703_Eval.brd"),
    12775: ("RFM69HCW_Breakout", "bbdeb90abd7d484141efe302b7735fe7d42c3550", "hardware/RFM69HCW_BOB.brd"),
})

RFM_SKETCH = """
// SparkFun RFM69HCW breakout: read the chip's version register over SPI, no library.
// Wiring: 3.3V -> 3V3, G (GND) -> GND. The RFM69HCW is a 3.3 V part and an Uno's SPI pins are 5 V: on an Uno put a level shifter on
// NSS (D10), MOSI (D11) and SCK (D13), and take MISO (D12) from the board directly. A 3.3 V board needs no shifter.
// RegVersion is register 0x10 and reads 0x24 (datasheet register table). Bit 7 of the address byte set means write.

#include <SPI.h>

const int NSS = 10;

void setup() {
  Serial.begin(9600);
  pinMode(NSS, OUTPUT);
  digitalWrite(NSS, HIGH);
  SPI.begin();
}

void loop() {
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE0));
  digitalWrite(NSS, LOW);
  SPI.transfer(0x10);             // read RegVersion
  byte v = SPI.transfer(0x00);
  digitalWrite(NSS, HIGH);
  SPI.endTransaction();
  Serial.print("RegVersion = 0x");
  Serial.println(v, HEX);
  delay(1000);
}
"""


def run():
    # ------------------------------------------------------------ 1. Si4703 FM tuner evaluation board
    bd(12938, "sparkfun-fm-tuner-si4703-eval", "FM Tuner evaluation board Si4703 (SparkFun)", "Si4703",
       "An FM radio receiver board with RDS: it tunes stations and reads station and song names. Plug in headphones and their cable is the antenna.",
       [["Supply", "3.3 V; chip VD and VA 2.7 V to 3.6 V (datasheet table 3)"], ["Control", "I2C (2-wire) or 3-wire (guide)"], ["Features", "FM tuner with RDS and RBDS (product page)"],
        ["Board", "22.86 x 31.75 mm (Eagle file)"]],
       ["It is a 3.3 V board. The guide says the chip tolerates up to 5 V on its supply, but the communication pins are only 3.3 V tolerant: use a 3.3 V Arduino or a level shifter.",
        "The 3.3V and GND pins of the V13 board are swapped compared with older versions (guide), so check the silkscreen of your board.",
        "SEN is pulled high on the board to select I2C; changing SEN and SDIO together selects the 3-wire interface (guide).",
        "The board has no antenna of its own: plug headphones or a 3.5 mm audio cable into the jack and the cable works as the antenna (guide)."],
       [("JP1", ["GPIO2", "GPIO1", "!RST@RST", "!SEN@SEN", "SCLK", "SDIO", "3.3V@3V3", "GND"])],
       {"GPIO2": ("io", "General-purpose pin 2; can signal RDS ready, seek or tune complete (guide)."),
        "GPIO1": ("io", "General-purpose pin 1 (guide)."),
        "!RST": ("sig_in", "Reset pin, active low, for easy resetting of the module (guide)."),
        "!SEN": ("sig_in", "Serial enable: pulled high on the board to enable I2C; with SDIO it changes the control mode (guide)."),
        "SCLK": ("sig_in", "I2C clock (SCLK, guide)."),
        "SDIO": ("io", "I2C data (SDIO, guide)."),
        "3.3V": ("power", "3.3 V supply in: the chip's VD and VA range is 2.7 V to 3.6 V (datasheet).", {"accepts": [2.7, 3.6]})},
       guide=LEARN + "si4703-fm-radio-receiver-hookup-guide", accepts=(2.7, 3.6), category="module", interfaces=("I2C",),
       datasheet=("Silicon Labs Si4703 datasheet (SparkFun copy)", CDN + "learn_tutorials/2/7/4/Si4703_datasheet.pdf", "supply range VD and VA 2.7 V to 3.6 V"),
       extra_sources=[("SparkFun Si4703 evaluation board schematic (PDF)", "https://cdn.sparkfun.com/datasheets/Wireless/General/Si4703_Eval_v13.pdf", "header pins")],
       wiring=[dict(pin="3V3", to=f"{UNO}:3V3"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="SDIO", to=f"{UNO}:SDA"), dict(pin="SCLK", to=f"{UNO}:SCL")],
       expect="It prints the address the tuner answers on once SEN is high and RST has been released.",
       chip_text="The Si4703 from Silicon Labs: a single-chip FM tuner with RDS/RBDS (product page).",
       note="The audio jack and antenna parts are drawn as simple boxes.")

    # ------------------------------------------------------------ 2. RFM69HCW
    bd(12775, "sparkfun-rfm69hcw-915mhz", "RFM69HCW 915 MHz wireless transceiver breakout (SparkFun)", "RFM69",
       "A small sub-GHz radio module that sends data between nodes up to a few hundred metres, over SPI, with AES encryption.",
       [["Frequency", "915 MHz (product page)"], ["Transmit power", "-18 dBm to +20 dBm (100 mW) in 1 dBm steps (product page)"], ["Bit rates (FSK)", "1.2 kbps to 300 kbps (product page)"],
        ["Supply", "1.8 V to 3.6 V (product page, datasheet)"], ["Receive sensitivity", "down to -120 dBm at 1.2 kbps (product page)"], ["Board", "27.94 x 20.32 mm (Eagle file)"]],
       ["It is a 3.3 V part (1.8 V to 3.6 V) and its SPI pins are not 5 V tolerant: a 5 V Arduino needs a level shifter (guide).",
        "It needs at least 130 mA at 3.3 V when transmitting (guide): a weak FTDI supply is not enough.",
        "The 915 MHz version is for the Americas; the 434 MHz version is for Europe, Asia and Africa (guide). Check your local rules.",
        "Add a wire antenna to the ANT pad. The pad names O, I, C, S and R on the silkscreen are MISO, MOSI, SCK, NSS and RESET (guide)."],
       [("JP1", ["3.3V@3V3", "G@GND"]), ("JP2", ["O@MISO", "I@MOSI", "C@SCK", "S@NSS", "R@RESET"]), ("JP3", ["=DIO0@DIO0"]),
        ("JP4", ["1@DIO1", "2@DIO2", "3@DIO3", "4@DIO4", "5@DIO5"]), ("JP5", ["G@GND_B", "A@ANT", "GND@GND_C"])],
       {"3.3V": ("power", "3.3 V supply in: 1.8 V to 3.6 V (product page, datasheet). Needs at least 130 mA when transmitting (guide).", {"accepts": [1.8, 3.6]}),
        "G": ("gnd", "Ground."),
        "O": ("sig_out", "MISO: data from the RFM69HCW to the microcontroller (guide)."),
        "I": ("sig_in", "MOSI: data from the microcontroller to the RFM69HCW (guide)."),
        "C": ("sig_in", "SCK: SPI clock (guide)."),
        "S": ("sig_in", "NSS: SPI chip select (guide)."),
        "R": ("sig_in", "Reset (datasheet)."),
        "DIO0": ("sig_out", "Digital I/O 0, software configured; used as the receive interrupt (guide)."),
        "1": ("io", "Digital I/O 1, software configured (datasheet)."), "2": ("io", "Digital I/O 2, software configured (datasheet)."),
        "3": ("io", "Digital I/O 3, software configured (datasheet)."), "4": ("io", "Digital I/O 4, software configured (datasheet)."),
        "5": ("io", "Digital I/O 5, software configured (datasheet)."),
        "A": ("lead", "Antenna pad: solder a quarter-wave wire here (guide)."),
        "GND": ("gnd", "Ground (antenna side).")},
       guide=LEARN + "rfm69hcw-hookup-guide", accepts=(1.8, 3.6), category="module", interfaces=("SPI",), logic_v=3.3, drives=3.3,
       datasheet=("HopeRF RFM69HCW datasheet (SparkFun copy)", CDN.replace("assets/", "") + "datasheets/Wireless/General/RFM69HCW-V1.1.pdf", "operating range 1.8 V to 3.6 V, pins, RegVersion 0x24"),
       extra_sources=[("SparkFun RFM69HCW breakout schematic (PDF)", CDN.replace("assets/", "") + "datasheets/Wireless/General/RFM69HCW_BOB.pdf", "header pins")],
       wiring=[dict(pin="3V3", to=f"{UNO}:3V3"), dict(pin="GND", to=f"{UNO}:GND_1")],
       sketch=RFM_SKETCH, sketch_name="read_version", code_title="Read the chip version over SPI",
       chip_text="The RFM69HCW from HopeRF: a 915 MHz ISM-band FSK/OOK transceiver module (product page).",
       note="The second header's pads are from the Eagle schematic nets where the board silkscreen shows only a letter or digit.")


if __name__ == "__main__":
    run()
