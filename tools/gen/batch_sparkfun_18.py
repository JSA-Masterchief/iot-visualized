"""Batch: SparkFun breakout boards, part 11 (sparkfun4 group, third run, round 15): STTS22H temperature, AS7263 NIR spectral sensor,
SPH8878LR5H-1 analog microphone, Qwiic NFC/RFID tag (ST25DV64KC), USB-C breakout.

    python batch_sparkfun_18.py <folder with <product id>.brd files>

Same method as batch_sparkfun_16.py / _17.py.
"""
from batch_sparkfun_7 import bd, gh, EG, LEARN, CDN, RAWGH, Q33  # noqa: F401
from common import UNO

EG.update({
    21262: ("SparkFun_Temperature_Sensor-STTS22H", "9d0e0f48df40bdf507b0101b32ba3f23b96b763a", "Hardware/Qwiic/SparkFun_Temperature_Sensor-STTS22H.brd"),
    19035: ("SparkFun_Qwiic_RFID_Tag_ST25DV64KC", "3769d5a44c71c0aa3b8b94126b3d8e426dc7eeb4", "Hardware/Qwiic_RFID_Tag.brd"),
    19389: ("SparkFun_Analog_MEMS_Microphone_Breakout_SPH8878LR5H-1", "4d01f22a9be9f5e66b14664ec486083617988b34", "Hardware/SparkFun_Analog_MEMS_Microphone_Breakout_SPH8878LR5H-1.brd"),
    14351: ("Qwiic_Spectral_Sensor_AS726X", "4a5ba39e5a32962e019a8dc454d0946af5c83de7", "Hardware/Qwiic_Spectral_Sensor-AS726x.brd"),
    15100: ("USB-C-Breakout", "c37b0849e0db8a6f9a3df06f9301f303fe85cd8f", "Hardware/USB-C-Breakout.brd"),
})

MIC_SKETCH = """
// SparkFun Analog MEMS Microphone (SPH8878LR5H-1): measure how loud it is, no library.
// Wiring: VCC -> 3V3, GND -> GND, AUD -> A0.
// The on-board op-amp biases the signal at half of VCC (product page), so the loudness is how far the reading swings around the middle.

void setup() {
  Serial.begin(9600);
}

void loop() {
  int lo = 1023, hi = 0;
  unsigned long start = millis();
  while (millis() - start < 50) {           // look at 50 ms of signal
    int v = analogRead(A0);
    if (v < lo) lo = v;
    if (v > hi) hi = v;
  }
  Serial.println(hi - lo);                  // peak to peak
}
"""

USBC_SKETCH = """
// SparkFun USB-C breakout: this board only breaks out the USB-C connector pins, so there is no logic to run.
// It carries VBUS, GND, CC1, CC2, D+ and D- to a 0.1 inch header (product page). This sketch only blinks the Uno's own LED
// so the project still builds.

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
}

void loop() {
  digitalWrite(LED_BUILTIN, HIGH);
  delay(500);
  digitalWrite(LED_BUILTIN, LOW);
  delay(500);
}
"""


def run():
    # ------------------------------------------------------------ 1. STTS22H
    bd(21262, "sparkfun-stts22h-qwiic", "STTS22H temperature sensor (SparkFun Qwiic)", "STTS22H",
       "A high-accuracy digital temperature sensor from ST on a Qwiic board, with a one-shot mode for battery projects and a programmable alert pin.",
       [["Supply", "1.5 V to 3.6 V (product page, datasheet); typically 3.3 V on the Qwiic cable (product page)"], ["Accuracy", "+/-0.5 C max from -10 C to 60 C (product page)"],
        ["Operating temperature", "-40 C to +125 C (product page)"], ["One-shot current", "1.75 uA (product page)"],
        ["I2C address", "0x3C default, with 0x3E, 0x38 and 0x3F selectable by jumpers (product page)"], ["Board", "25.4 x 25.4 mm (Eagle file)"]],
       ["It is a 3.3 V part (1.5 V to 3.6 V): do not give it 5 V.",
        "The board has 2.2 kOhm I2C pull-ups built in (product page); disable them if other boards on the bus already have pull-ups.",
        "The address jumpers on the back select 0x3C, 0x3E, 0x38 or 0x3F, so up to four sensors can share a bus (product page).",
        "INT is the alert output that flags the user-selected high or low temperature threshold (product page)."],
       [("J3", ["GND", "3V3", "SDA", "SCL", "INT"])],
       {"INT": ("sig_out", "Interrupt (alert) output: signals when the high or low temperature threshold is exceeded (product page).")},
       guide=LEARN + "2757", accepts=(1.5, 3.6),
       datasheet=("ST STTS22H datasheet (SparkFun copy)", CDN + "3/0/b/7/6/STTS22h-Datasheet.pdf", "supply range 1.5 V to 3.6 V, four I2C addresses"),
       extra_sources=[("SparkFun STTS22H schematic (PDF)", CDN + "1/a/7/2/1/SparkFun_Temperature_Sensor-STTS22H-Schematic.pdf", "header pins")],
       expect="Expect 0x3C.",
       chip_text="The STTS22H from STMicroelectronics: an ultralow-power digital temperature sensor in a 2 mm UDFN package (product page).")

    # ------------------------------------------------------------ 2. AS7263
    bd(14351, "sparkfun-as7263-qwiic", "AS7263 NIR spectral sensor (SparkFun Qwiic)", "AS7263",
       "A six-channel near-infrared spectrometer (610 to 860 nm) on a Qwiic board, read over I2C or a serial AT-command port.",
       [["Channels", "six near-IR: 610, 680, 730, 760, 810 and 860 nm, 20 nm FWHM (product page)"], ["Supply", "2.7 V to 3.6 V (product page, datasheet)"],
        ["ADC", "16-bit (product page)"], ["I2C address", "0x49 (guide)"], ["Board", "25.4 x 25.4 mm (Eagle file)"]],
       ["It is a 3.3 V part (2.7 V to 3.6 V on the product page). Do not give it 5 V.",
        "I2C is the default; the serial AT-command mode needs solder jumpers changed (guide). Both the AS7262 and AS7263 answer on 0x49, so use a multiplexer to run both on one bus (guide).",
        "!INT is the interrupt output, active low, and !RST is the chip's reset, active low (datasheet).",
        "The board also has an FTDI-style serial header and flash programming pads, which are not modelled as pins."],
       [("J8", ["GND", "3V3", "SDA", "SCL"]), ("J3", ["!INT@INT", "!RST@RST"])],
       {"!INT": ("sig_out", "Interrupt output, active low (datasheet INT).", {"drives_v": 0}),
        "!RST": ("sig_in", "Reset input, active low (datasheet RESN).")},
       guide=LEARN + "as726x-nirvi", accepts=(2.7, 3.6),
       datasheet=("ams AS7263 datasheet (SparkFun copy)", CDN + "1/b/7/3/b/AS7263.pdf", "supply 2.7 V to 3.6 V for I2C, RESN and INT active low"),
       extra_sources=[("SparkFun AS726x schematic (PDF)", CDN + "8/4/2/2/f/Qwiic_Spectral_Sensor-AS726x_v10.pdf", "header pins")],
       expect="Expect 0x49.",
       chip_text="The AS7263 from ams: a six-channel near-infrared spectral sensor with a built-in LED driver (product page).")

    # ------------------------------------------------------------ 3. SPH8878LR5H-1 microphone
    bd(19389, "sparkfun-mems-mic-sph8878", "Analog MEMS microphone SPH8878LR5H-1 (SparkFun)", "SPH8878",
       "A Knowles analog MEMS microphone on a small board with an op-amp that boosts its output and centres it at half the supply, ready for an ADC.",
       [["Supply", "2.3 V to 3.6 V (guide)"], ["Supply current", "about 265 uA (guide)"], ["Output", "about 200 mV peak to peak for normal speech a few feet away (product page)"],
        ["Op-amp", "OPA344, adds a bias of 1/2 VCC (product page)"], ["Acoustic overload point", "134 dB SPL (guide)"], ["Board", "13.97 x 10.16 mm (Eagle file)"]],
       ["It is a 3.3 V part: the guide gives 2.3 V to 3.6 V. Do not give it 5 V.",
        "The output sits at half of VCC with the audio riding on it, so read the swing, not the absolute value (product page).",
        "The microphone port is on the bottom of the board, so mount it over a hole (product page).",
        "The board has a second test pad (OUT-) that is not modelled as a pin."],
       [("JP1", ["VCC", "GND", "AUD"])],
       {"VCC": ("power", "Supply in: 2.3 V to 3.6 V (guide).", {"accepts": [2.3, 3.6]}),
        "AUD": ("sig_out", "Audio output, biased at half of VCC (product page). About 200 mV peak to peak for normal speech.")},
       guide=LEARN + "analog-mems-microphone-breakout---sph8878lr5h-1-hookup-guide", accepts=(2.3, 3.6), category="module", interfaces=("Analog audio",), logic_v=3.3, drives=1.65,
       datasheet=("Knowles SPH8878LR5H-1 datasheet (SparkFun copy)", CDN + "0/5/8/b/1/SPH8878LR5H-1_Lovato_DS.pdf", "the microphone chip"),
       extra_sources=[("SparkFun SPH8878LR5H-1 microphone schematic (PDF)", CDN + "7/5/6/e/d/SparkFun_Analog_MEMS_Microphone_Breakout_SPH8878LR5H-1.pdf", "header pins")],
       wiring=[dict(pin="VCC", to=f"{UNO}:3V3"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="AUD", to=f"{UNO}:A0")],
       sketch=MIC_SKETCH, sketch_name="read_loudness", code_title="Measure the loudness",
       chip_text="The SPH8878LR5H-1 from Knowles: a bottom-port analog MEMS microphone (product page).")

    # ------------------------------------------------------------ 4. Qwiic NFC / RFID tag
    bd(19035, "sparkfun-qwiic-nfc-tag-st25dv64kc", "Qwiic Dynamic NFC/RFID Tag ST25DV64KC (SparkFun)", "ST25DV64",
       "A 64-kbit EEPROM that you can read and write both over I2C and wirelessly from a phone, even when your own circuit is off.",
       [["Memory", "64 kbit (8 kbytes) EEPROM (product page)"], ["Chip supply", "1.8 V to 5.5 V; 3.3 V in a Qwiic circuit (guide)"], ["RF standard", "ISO/IEC 15693 and NFC Forum Type 5 (product page)"],
        ["Read range", "a few centimetres with a phone (product page)"], ["Board", "25.4 x 25.4 mm (Eagle file)"]],
       ["The tag can be read and written over NFC while the board is unpowered (product page).",
        "GPO is an open interrupt-style output, pulled up through 10 kOhm by a jumper that is closed by default (guide).",
        "VEH is the energy-harvesting output: it gives an analog voltage when harvesting is enabled and a strong RF field is present (guide).",
        "The I2C pull-ups come through a jumper that is closed by default (guide). The datasheet SparkFun links is the ST25DV-KC family datasheet."],
       [("J3", ["GND", "3V3", "SDA", "SCL", "GPO", "VEH"])],
       {"GPO": ("sig_out", "General-purpose interrupt output; pulled up to VCC through 10 kOhm by a jumper (guide)."),
        "VEH": ("lead", "Energy-harvesting output: an analog voltage when harvesting mode is on and the RF field is strong enough (guide).")},
       guide=LEARN + "qwiic-dynamic-nfcrfid-tag-hookup-guide", accepts=(3.0, 3.6),
       datasheet=("ST ST25DV-KC datasheet (SparkFun copy, ST25DV04KC)", CDN + "f/5/4/e/d/st25dv04kc-2450072.pdf", "supply range 1.8 V to 5.5 V, I2C interface"),
       extra_sources=[("SparkFun Qwiic RFID tag schematic (PDF)", CDN + "c/a/a/7/b/Qwiic_RFID_Tag.pdf", "header pins")],
       expect="It prints the address the tag answers on.",
       chip_text="The ST25DV64KC from STMicroelectronics: a dynamic NFC/RFID tag with 64 kbit of EEPROM (product page).")

    # ------------------------------------------------------------ 5. USB-C breakout
    bd(15100, "sparkfun-usb-c-breakout", "USB-C breakout, horizontal (SparkFun)", "USB-C",
       "A USB-C receptacle on a 0.1 inch header: VBUS, GND, CC1, CC2, D+ and D- come out as pins, so you can add USB-C to a project without soldering SMD pads.",
       [["Power", "nominal 1.5 A, up to 3 A depending on the upstream device (product page)"], ["Connector", "USB Type-C, reversible (product page)"],
        ["Dimensions", "22.1 mm x 14 mm x 4.9 mm (product page)"], ["Weight", "1.35 g (product page)"]],
       ["The board only breaks out the connector: CC1 and CC2 carry no resistors here, so a host that needs the sink pull-downs will not supply power until you add them.",
        "D+ and D- are the USB 2.0 data pair; CC1 and CC2 are the configuration channel pins (product page).",
        "The power you get depends on the upstream device: nominal 1.5 A, up to 3 A (product page)."],
       [("J3", ["=CC2@CC2", "=D+@DP", "=D-@DM", "=CC1@CC1", "=GND@GND", "=VBUS@VBUS"])],
       {"CC2": ("lead", "USB-C configuration channel 2 (CC2)."), "D+": ("lead", "USB D+ data line."), "D-": ("lead", "USB D- data line."),
        "CC1": ("lead", "USB-C configuration channel 1 (CC1)."),
        "VBUS": ("lead", "USB bus power from the host: nominal 1.5 A, up to 3 A depending on the upstream device (product page).")},
       guide=None, accepts=(3.0, 5.5), category="module", interfaces=("USB",), logic_v=5.0, drives=0,
       datasheet=("USB-C connector datasheet (SparkFun copy)", CDN + "e/b/4/f/7/USB-C_Datasheet.pdf", "the receptacle"),
       extra_sources=[("SparkFun USB-C breakout schematic (PDF)", CDN + "6/1/7/9/8/USB-C-Breakout_Schematic.pdf", "header pins")],
       wiring=[], sketch=USBC_SKETCH, sketch_name="blink_only", code_title="Nothing to run on this board",
       chip_text="The USB Type-C receptacle (product page).")


if __name__ == "__main__":
    run()
