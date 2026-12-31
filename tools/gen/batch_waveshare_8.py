"""Batch: Waveshare Raspberry Pi HATs and Pico add-ons (round 15, group waveshare3, second run).

RPi Relay Board, RPi Relay Board (B), Motor Driver HAT and High-Precision AD HAT plug onto the 40-pin header; their pins are the
Pi header pins the wiki tables list (BCM number and physical pin). Pico-LoRa-SX1262 plugs onto a Pico; Pico-Relay-B is wired to one.
The wiki pages give no board outline for the Pi HATs, so the Raspberry Pi HAT outline (65 x 56.5 mm) is assumed.

    python tools/gen/batch_waveshare_8.py      (from the repo root; writes components/<id>/)
"""
from ws_common import sensor_module, src, vccp, GNDP
from ws_hat import *
from common import S, pin, part, emit
import batch_picohat_1 as ph

HATG = HAT
PIN_NOTE = "The wiki gives no board outline, so the 65 x 56.5 mm Raspberry Pi HAT outline is assumed (a model choice); chips and terminals are boxes placed by eye."


def gpio_py(title, names, mode_out=True):
    return (title, "\n".join([
        "# " + title, "# Uses gpiozero (preinstalled on Raspberry Pi OS). The BCM pins are the ones in the wiki's table.",
        "from gpiozero import OutputDevice", "from time import sleep", "",
        f"PINS = {names}", "relays = [OutputDevice(p, active_high=False, initial_value=False) for p in PINS]",
        "for i, r in enumerate(relays, 1):", "    r.on()", "    print('channel', i, 'on')", "    sleep(0.5)", "    r.off()", "    print('channel', i, 'off')", ""]))


def relay_hat(cid, name, summary, chans, page, used, specs, extra_gotcha):
    pins = [hpin("5V", 2, "lead", "5 V from the header. The wiki says to connect 5V, 3.3V and GND when wiring by cable instead of the header (it gives no voltage range).", wire=True),
            hpin("3V3", 1, "lead", "3.3 V from the header (same wiki note).", wire=True),
            hpin("GND_6", 6, "gnd", "Ground (same wiki note; any header ground pin).")]
    for i, (pn, bcm) in enumerate(chans, 1):
        pins.append(hpin(f"CH{i}", pn, "sig_in", f"Relay channel {i} control, BCM{bcm} (wiki table: RPi pin {pn}). The wiki says the channel is low active: a low level lights its LED and closes NO.", tags=[f"GPIO{bcm}", "low active"]))
    names = [b for _p, b in chans]
    body = [f'kit.box("relay{i}", 15.0, 15.5, 15.0, {-20 + 13 * (i - 1) if chans.__len__() <= 3 else -26 + 7.5 * ((i - 1) % 8)}, {-12 if chans.__len__() <= 3 else -14 + 0}, BT, P["plastic"], 0.5)' for i in range(1, len(chans) + 1)]
    parts = [(part("relays", f"{len(chans)} relays", f"The {len(chans)} power relays with NO and NC contacts on screw terminals (wiki)."), 0.0, -12.0, BT + 8.0)]
    hat(cid, name, HATG, pins, body, parts,
        dict(name=name, summary=summary, interfaces=["GPIO"], specs=specs,
             gotchas=["All channels are low active (wiki): a low level on the Pi pin switches the relay on. Remember to fit the Relay_JMP jumper, otherwise the Pi cannot control the relays.",
                      "The wiki's page gives no contact rating for this board: do not assume mains-rated switching without checking the relay's own datasheet.", extra_gotcha],
             model_notes="Pin numbers and BCM numbers are the wiki's channel table. " + PIN_NOTE + " The relay screw terminals are not named pins in the wiki and are not modelled.",
             sources=[src(f"Waveshare wiki: {name}", page, used), PI_SRC],
             code=dict(title="Switch each relay in turn", fqbn="python", libraries=["gpiozero"])),
        "relay_cycle", gpio_py("Switch each relay in turn", names)[1], size_note="")


relay_hat("waveshare-rpi-relay-board", "Waveshare RPi Relay Board (3 channels)", "A Raspberry Pi expansion board with three power relays, controlled from BCM26, BCM20 and BCM21 through the Relay_JMP jumper.",
          [(37, 26), (38, 20), (40, 21)], "RPi_Relay_Board",
          "channel table (CH1 pin 37 BCM26, CH2 pin 38 BCM20, CH3 pin 40 BCM21), Relay_JMP jumper and low-active description",
          [["Relay channels", "3 (wiki)"], ["CH1", "RPi pin 37, wiringPi P25, BCM 26 (wiki)"], ["CH2", "RPi pin 38, wiringPi P28, BCM 20 (wiki)"], ["CH3", "RPi pin 40, wiringPi P29, BCM 21 (wiki)"], ["Control", "low active (wiki)"]],
          "The PCB labels follow the wiringPi numbers, not the BCM ones (wiki).")

relay_hat("waveshare-rpi-relay-board-b", "Waveshare RPi Relay Board (B) (8 channels)", "A Raspberry Pi expansion board with eight power relays on BCM5, 6, 13, 16, 19, 20, 21 and 26 through the Relay_JMP jumpers.",
          [(29, 5), (31, 6), (33, 13), (36, 16), (35, 19), (38, 20), (40, 21), (37, 26)], "RPi_Relay_Board_(B)",
          "channel table (CH1 pin 29 BCM5, CH2 31 BCM6, CH3 33 BCM13, CH4 36 BCM16, CH5 35 BCM19, CH6 38 BCM20, CH7 40 BCM21, CH8 37 BCM26) and Relay_JMP jumper note",
          [["Relay channels", "8 (wiki)"], ["CH1", "RPi pin 29, wiringPi P21, BCM 5 (wiki)"], ["CH2", "RPi pin 31, wiringPi P22, BCM 6 (wiki)"], ["CH3", "RPi pin 33, wiringPi P23, BCM 13 (wiki)"],
           ["CH4", "RPi pin 36, wiringPi P27, BCM 16 (wiki)"], ["CH5", "RPi pin 35, wiringPi P24, BCM 19 (wiki)"], ["CH6", "RPi pin 38, wiringPi P28, BCM 20 (wiki)"],
           ["CH7", "RPi pin 40, wiringPi P29, BCM 21 (wiki)"], ["CH8", "RPi pin 37, wiringPi P25, BCM 26 (wiki)"]],
          "The silk screen on the PCB follows the BCM numbers on this board (wiki).")

# ---- Motor Driver HAT
MD_PINS = [hpin("5V", 2, "lead", "5 V pin of the header. The wiki's interface table lists 5V; its MP1854 regulator makes this rail and powers the Pi (wiki)."),
           hpin("3V3", 1, "lead", "3.3 V pin of the header (wiki interface table: 3V3)."),
           hpin("GND_6", 6, "gnd", "Ground (wiki interface table: GND)."),
           hpin("SDA", 3, "io", "I2C data to the PCA9685 (wiki interface table: I2C Data Pin; header pin 3 is SDA on the Pi).", tags=["I2C SDA"]),
           hpin("SCL", 5, "sig_in", "I2C clock to the PCA9685 (wiki interface table: I2C Clock Pin; header pin 5 is SCL on the Pi).", tags=["I2C SCL"]),
           xpin("VIN", "power", "Driver voltage for the motors, 6-12V (wiki interface table). The wiki also says it feeds the 5V regulator.", -26.0, -20.0, accepts=[6.0, 12.0]),
           xpin("A1", "lead", "Positive pole of motor A (wiki).", -14.0, -20.0), xpin("A2", "lead", "Negative pole of motor A (wiki).", -9.0, -20.0),
           xpin("B1", "lead", "Positive pole of motor B (wiki).", 9.0, -20.0), xpin("B2", "lead", "Negative pole of motor B (wiki).", 14.0, -20.0)]
MD_SK = ("Scan the I2C bus for the PCA9685", "\n".join([
    "# Scan I2C bus 1 (GPIO2 SDA, GPIO3 SCL) for the Motor Driver HAT's PCA9685. Needs smbus2: pip install smbus2.",
    "from smbus2 import SMBus", "", "found = []", "with SMBus(1) as bus:", "    for addr in range(0x03, 0x78):",
    "        try:", "            bus.read_byte(addr)", "            found.append(addr)", "        except OSError:", "            pass",
    "print('Devices:', [hex(a) for a in found])", ""]))
hat("waveshare-motor-driver-hat", "Waveshare Motor Driver HAT", HATG, MD_PINS,
    ['kit.box("tb6612", 9.0, 5.0, 1.4, -14.0, -6.0, BT, P["ic"], 0.2)', 'kit.box("pca9685", 7.0, 7.0, 1.4, 0.0, -6.0, BT, P["ic"], 0.2)',
     'kit.box("terminal", 40.0, 8.0, 8.0, -4.0, -22.0, BT, P["plastic"], 0.5)'],
    [(part("pca9685", "PCA9685 PWM driver", "12-bit hardware PWM over I2C; 5 address jumpers allow 32 boards (wiki)."), 0.0, -6.0, BT + 1.4),
     (part("tb6612", "TB6612FNG motor driver", "Dual H-bridge for motors A and B (wiki)."), -14.0, -6.0, BT + 1.4),
     (part("terminal", "Screw terminals", "VIN, A1, A2, B1 and B2 (wiki interface table)."), -4.0, -22.0, BT + 4.0)],
    dict(name="Waveshare Motor Driver HAT", summary="A Raspberry Pi HAT with a PCA9685 PWM chip and a TB6612FNG dual H-bridge on I2C, running two DC motors from a 6-12 V supply and powering the Pi from a 5 V regulator.",
         interfaces=["I2C"],
         specs=[["PWM chip", "PCA9685, 12-bit hardware PWM (wiki)"], ["Motor driver", "TB6612FNG dual H-bridge (wiki)"], ["Address jumpers", "5, stackable up to 32 modules (wiki)"],
                ["VIN", "6-12V (wiki interface table)"], ["Regulator", "5V, up to 3A output current (wiki)"], ["Regulator input range", "MP1854, 4.5V to 28V input (wiki)"]],
         gotchas=["VIN is also the 5 V regulator's input and powers the Raspberry Pi through it (wiki): the Pi runs from VIN when this HAT is fitted.",
                  "The wiki says the MP1854 chip accepts 4.5V to 28V but VIN also supplies the motors, so keep to the 6-12V the table gives.",
                  "The wiki's interface table lists 5V, 3V3, GND, SDA and SCL without header pin numbers; the standard Raspberry Pi header positions are used."],
         model_notes="The wiki gives no board outline, so the 65 x 56.5 mm HAT outline is assumed. The five screw-terminal pins sit along the lower edge at positions chosen by eye. Chip bodies are boxes placed by eye.",
         sources=[src("Waveshare wiki: Motor Driver HAT", "Motor_Driver_HAT", "features (PCA9685, TB6612FNG, 5 address jumpers, 32 modules, 3A 5V regulator), interface table 5V 3V3 GND SDA SCL VIN(6-12V) A1 A2 B1 B2, MP1854 4.5V to 28V"), PI_SRC],
         code=dict(title="Scan the I2C bus for the PCA9685", fqbn="python", libraries=["smbus2"])),
    "i2c_scan", MD_SK[1])

# ---- High-Precision AD HAT
AD_PINS = [hpin("5V", 2, "lead", "5 V from the header. The wiki says AVDD must be connected to 5 V for the chip to work when used from another controller; it gives no range."),
           hpin("GND_6", 6, "gnd", "Ground."),
           hpin("DRDY", 11, "sig_out", "ADS1263 data output ready, low active (wiki: BCM17).", tags=["GPIO17"]),
           hpin("RESET", 12, "sig_in", "ADS1263 reset input (wiki: BCM18).", tags=["GPIO18"]),
           hpin("CS", 15, "sig_in", "ADS1263 chip select, low active (wiki: BCM22).", tags=["GPIO22"]),
           hpin("DIN", 19, "sig_in", "SPI data input (wiki: BCM10, MOSI).", tags=["GPIO10", "SPI MOSI"]),
           hpin("DOUT", 21, "sig_out", "SPI data output (wiki: BCM9, MISO).", tags=["GPIO9", "SPI MISO"]),
           hpin("SCK", 23, "sig_in", "SPI clock (wiki: BCM11).", tags=["GPIO11", "SPI SCK"]),
           hpin("DIN0", 31, "sig_in", "Digital input signal (wiki: BCM6).", tags=["GPIO6"]),
           hpin("DIN1", 33, "sig_in", "Digital input signal (wiki: BCM13).", tags=["GPIO13"]),
           hpin("DIN2", 35, "sig_in", "Digital input signal (wiki: BCM19).", tags=["GPIO19"]),
           hpin("DIN3", 37, "sig_in", "Digital input signal (wiki: BCM26).", tags=["GPIO26"])]
AD_SK = ("Read DRDY and reset the ADS1263", "\n".join([
    "# Pulse RESET (BCM18) and print the DRDY line (BCM17) of the High-Precision AD HAT. Uses gpiozero.",
    "from gpiozero import DigitalOutputDevice, DigitalInputDevice", "from time import sleep", "",
    "reset = DigitalOutputDevice(18, initial_value=True)", "drdy = DigitalInputDevice(17)", "reset.off()", "sleep(0.2)", "reset.on()", "sleep(0.5)",
    "print('DRDY (low = data ready):', drdy.value)", ""]))
hat("waveshare-high-precision-ad-hat", "Waveshare High-Precision AD HAT", HATG, AD_PINS,
    ['kit.box("ads1263", 9.0, 9.0, 1.4, -10.0, -10.0, BT, P["ic"], 0.2)', 'kit.box("terminal", 40.0, 8.0, 8.0, 0.0, -22.0, BT, P["plastic"], 0.5)'],
    [(part("adc", "ADS1263 ADC", "10-channel 32-bit delta-sigma ADC on SPI (wiki)."), -10.0, -10.0, BT + 1.4),
     (part("terminal", "AD screw terminals", "Analog inputs and analog supply (wiki)."), 0.0, -22.0, BT + 4.0)],
    dict(name="Waveshare High-Precision AD HAT", summary="A Raspberry Pi HAT with an ADS1263 10-channel 32-bit ADC on SPI, with DRDY, RESET, CS and four digital inputs.",
         interfaces=["SPI"],
         specs=[["Resolution", "32 bits (wiki)"], ["Input channels", "10 (wiki)"], ["Sample rate (max)", "38.4 kSPS (wiki)"], ["PGA magnification (max)", "32 (wiki)"],
                ["Input voltage range (max)", "2.5V, 5V (wiki)"], ["Input voltage range (min)", "-2.5V, 0V (wiki)"], ["Bus", "SPI (wiki)"]],
         gotchas=["The wiki says that when other controllers drive the 8-pin control header, AVDD must also be connected to 5 V or the chip does not work.",
                  "The board is single-ended by default: AVDD to 5 V, AVSS to GND, COM to GND (wiki). Differential mode needs a software and wiring change described on the wiki.",
                  "The wiki's pin table gives BCM numbers; the physical pin numbers are the standard Raspberry Pi header positions."],
         model_notes="The wiki gives no board outline, so the 65 x 56.5 mm HAT outline is assumed. The AD input terminals are not named in the pin table and are not modelled as pins. The pin table lists SCK twice; it is modelled once.",
         sources=[src("Waveshare wiki: High-Precision AD HAT", "High-Precision_AD_HAT", "specification (32 bits, 10 channels, 38.4 kSPS, PGA 32, SPI, input ranges) and Pinout table DRDY P17, RESET P18, CS P22, DIN P10, DOUT P9, SCK P11, DIN0 6, DIN1 13, DIN2 19, DIN3 26"), PI_SRC],
         code=dict(title="Read DRDY and reset the ADS1263", fqbn="python", libraries=["gpiozero"])),
    "ad_drdy", AD_SK[1])

# ---- Pico-LoRa-SX1262
LORA = [ph.hp("VSYS", 39, "lead", "VCC on the module, fed from VSYS (wiki table: Power Input). The wiki lists a working voltage of 5V."),
        ph.hp("GND_38", 38, "gnd", "Ground (wiki table: GND)."),
        ph.hp("GP26", 31, "sig_out", "BAT_AD: onboard battery ADC pin (wiki table: GP26)."),
        ph.hp("GP20", 26, "sig_out", "LoRa_DIO1: SX1262 interrupt output pin or special function pin (wiki table: GP20)."),
        ph.hp("GP15", 20, "sig_in", "LoRa_RESET: reset, low active (wiki table: GP15)."),
        ph.hp("GP12", 16, "sig_out", "LoRa_MISO: SPI data output from the SX1262 (wiki table: GP12)."),
        ph.hp("GP11", 15, "sig_in", "LoRa_MOSI: SPI data input to the SX1262 (wiki table: GP11)."),
        ph.hp("GP10", 14, "sig_in", "LoRa_CLK: SPI clock (wiki table: GP10)."),
        ph.hp("GP3", 5, "sig_in", "LoRa_CS: SPI chip select, low active (wiki table: GP3)."),
        ph.hp("GP2", 4, "sig_out", "LoRa_BUSY: busy status output; high means the chip cannot take an SPI command (wiki table: GP2).")]
LORA_SK = r"""
// Reset the SX1262 on the Pico-LoRa-SX1262 (RESET on GP15, low active) and print the BUSY line (GP2). Library-free.
const int PIN_RESET = 15;
const int PIN_BUSY = 2;
const int PIN_CS = 3;

void setup() {
  Serial.begin(115200);
  pinMode(PIN_RESET, OUTPUT);
  pinMode(PIN_BUSY, INPUT);
  pinMode(PIN_CS, OUTPUT);
  digitalWrite(PIN_CS, HIGH);
  digitalWrite(PIN_RESET, LOW);
  delay(20);
  digitalWrite(PIN_RESET, HIGH);
  delay(100);
}

void loop() {
  Serial.print("BUSY = ");
  Serial.println(digitalRead(PIN_BUSY));
  delay(1000);
}
"""
LORA_BODY = ['kit.box("sx1262", 5.0, 5.0, 1.2, -3.0, 4.0, BT, kit.mat("ic_sx1262", (0.03, 0.03, 0.035), 0, .4), 0.0)', 'kit.box("antenna_conn", 4.0, 3.0, 2.0, 0.0, 22.0, BT, P["plastic"], 0.2)']
LORA_PARTS = [(part("sx1262", "SX1262 LoRa transceiver", "The LoRa radio. It talks to the Pico over SPI (GP10 to GP12) with CS on GP3 (wiki)."), -3.0, 4.0, BT + 1.2),
              (ph.SOCKET_PART, *ph.SOCKET_ANCHOR)]
ph.emit_hat("waveshare-pico-lora-sx1262", "Waveshare Pico-LoRa-SX1262.", 21, 52, LORA, LORA_PARTS, LORA_BODY,
    dict(name="Waveshare Pico-LoRa-SX1262", category="module", summary="A LoRa node add-on for the Raspberry Pi Pico with an SX1262 radio on SPI, the 868 MHz version, with a battery holder and charger.",
         interfaces=["SPI"],
         specs=[["RF chip", "SX1262 (wiki)"], ["Working band", "EU868 (863~870MHz) (wiki)"], ["Signal modulation", "LoRa/(G)FSK (wiki)"], ["Transmit power", "MAX@22dBm (adjustable)@3.3V (wiki)"],
                ["Working voltage", "5V (wiki)"], ["Transmit current", "45mA@14dBm (wiki)"], ["Receive current", "5.3mA@125KHz (wiki)"], ["Communication interface", "SPI (wiki)"],
                ["Working temperature", "-40 ~ 85 (wiki)"], ["Size", "21.00 x 52.00 mm (wiki)"]],
         gotchas=["This is the 868 MHz module: the wiki lists the EU868 band for it, so check your region's rules before transmitting.",
                  "The wiki's SPI bus frequency note: keep it below 18 MHz. BUSY high means the chip cannot accept a new SPI command.",
                  "GP2, GP3, GP10 to GP12, GP15, GP20 and GP26 are used by the module."],
         model_notes="Outline 21 x 52 mm is the wiki's size. Pin names and Pico pins are the wiki's table. The antenna connector and radio chip are boxes placed by eye. The board thickness and socket height are standard values.",
         sources=[src("Waveshare wiki: Pico-LoRa-SX1262", "Pico-LoRa-SX1262", "specification (SX1262, EU868 863~870MHz, LoRa/(G)FSK, 22dBm, 5V, 45mA, 5.3mA, SPI, -40 ~ 85, 21.00 x 52.00mm) and the LoRa/Pico pin table"), ph.PICO_DS_SRC],
         code=dict(title="Reset the SX1262 and read BUSY", fqbn="rp2040:rp2040:rpipico", libraries=[]),
         wiring=[ph.WIRE(p["id"]) for p, _n in LORA]),
    "lora_busy", LORA_SK)

# ---- Pico-Relay-B
RB = [vccp(5.0, 5.0, "Power input from VSYS (wiki table); the wiki's specification says the operating voltage is 5V."), GNDP]
for i, g in enumerate([21, 20, 19, 18, 17, 16, 15, 14], 1):
    RB.append(pin(f"CH{i}", f"CH{i}", "sig_in", f"Control pin of channel {i} (wiki table: GP{g}).", [f"GP{g}"]))
RB.append(pin("RGB", "RGB", "sig_in", "Control pin of the RGB LED (wiki table: GP13).", ["GP13"]))
RB_SK = ("Switch each Pico-Relay-B channel in turn", """
// Switch relay channels 1 to 8 on GP21 down to GP14, one at a time (wiki table). Library-free.
// The wiki does not state the control polarity: if the relays are on at start-up, swap HIGH and LOW.
const int CH[8] = {21, 20, 19, 18, 17, 16, 15, 14};

void setup() {
  for (int i = 0; i < 8; i++) {
    pinMode(CH[i], OUTPUT);
    digitalWrite(CH[i], LOW);
  }
}

void loop() {
  for (int i = 0; i < 8; i++) {
    digitalWrite(CH[i], HIGH);
    delay(500);
    digitalWrite(CH[i], LOW);
  }
}
""")
sensor_module("waveshare-pico-relay-b", "Waveshare Pico-Relay-B",
    "An industrial 8-channel relay module in a rail-mount enclosure for the Raspberry Pi Pico, with power-supply and optocoupler isolation. Channels on GP21 to GP14, RGB LED on GP13.",
    ["GPIO"],
    [["Relay channels", "8 ch (wiki)"], ["Contact form", "1NO 1NC (wiki)"], ["Contact rating", "10A 250V AC or <=10A 30V DC (wiki)"], ["Operating voltage", "5V (wiki)"],
     ["Communication interface", "Micro USB (wiki)"], ["Dimension", "88 (H) x 122 (V) mm (wiki)"]],
    RB,
    ["The Pico sits inside the enclosure (wiki), so the pins here are the wires to it, named as in the wiki's table.",
     "The wiki gives photocoupler isolation and an isolated supply for the contact side; the relay contacts carry mains if you wire them so: follow the rating the wiki gives (10A 250V AC or <=10A 30V DC).",
     "The wiki table does not state whether a high or low level closes a relay."],
    "Pico-Relay-B", "specification (8 ch, 1NO 1NC, 10A 250V AC or <=10A 30V DC, 5V, Micro USB, 88 x 122 mm) and the Relay B / Pico table VCC VSYS, GND, CH1 GP21 to CH8 GP14, RGB GP13",
    (88.0, 122.0), RB_SK, "relay_cycle",
    [{"pin": "VCC", "to": "raspberry-pi-pico:VSYS"}, {"pin": "GND", "to": "raspberry-pi-pico:GND_38"}] + [{"pin": f"CH{i}", "to": f"raspberry-pi-pico:GP{g}"} for i, g in enumerate([21, 20, 19, 18, 17, 16, 15, 14], 1)] + [{"pin": "RGB", "to": "raspberry-pi-pico:GP13"}],
    "Dimension 88 x 122 mm is the wiki's. The enclosure is drawn as a flat board with a box for the relays.", category="module", fqbn="rp2040:rp2040:rpipico")
