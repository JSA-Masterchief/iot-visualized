"""Batch: boards that share a proven layout (UNO R3, Nano, Pico) plus the Raspberry Pi Zero 2 W.
Each variant reuses the base board's header geometry and changes the chips, connectors and pin facts
according to its own datasheet."""
import copy
import json
import re
from common import COMP, S, pin, part, emit, kicad

base = lambda cid: json.loads((COMP / cid / "component.json").read_text(encoding="utf-8"))
src = lambda cid: (COMP / cid / "build.py").read_text(encoding="utf-8")


def head_of(build, marker):
    """Everything in a base build.py before `marker` (the header/outline part)."""
    i = build.index(marker)
    return build[:i]


def setp(pins, pid, **kw):
    for p in pins:
        if p["id"] == pid:
            p.update(kw)
            return p
    raise KeyError(pid)


# ------------------------------------------------------------------ UNO R4 Minima
uno = base("arduino-uno-r3")
r4 = copy.deepcopy(uno)
pins = r4["pins"]
for p in pins:
    if p["kind"] in ("gpio", "analog", "uart") and p["id"].startswith(("D", "A")):
        p["text"] = re.sub(r"Keep it under 20 mA \(40 mA is the absolute limit\)", "Keep it under 8 mA (the RA4M1's limit)", p["text"])
setp(pins, "D0", text="RX of Serial1. On the R4 the USB port talks to the chip directly, so D0/D1 are free for a second serial device.", tags=["Serial1 RX"], kind="gpio")
setp(pins, "D1", text="TX of Serial1 (USB is native, so this does not interfere with uploads).", tags=["Serial1 TX"], kind="gpio")
setp(pins, "A0", text="Analog input 0, and the only true analog output: a 12-bit DAC (analogWrite(A0, ...) after analogWriteResolution(12)).", tags=["ADC", "DAC"])
setp(pins, "VIN", text="Input from the barrel jack or a supply, 6 to 24 V recommended.", tags=["6-24 V"])
setp(pins, "IOREF", text="Logic level reference: 5 V on the R4 Minima, like the R3.")
r4_build = head_of(src("arduino-uno-r3"), "# ---- connectors") + '''
# ---- UNO R4 Minima: USB-C, RA4M1 in a 64-pin LQFP, no second USB chip (approximate placement)
kit.box("usb_c", 9.0, 7.5, 3.2, X(-26.3), Y(35.5), BT, P["steel"], 1.2)
kit.box("usb_c_mouth", 0.3, 6.0, 1.6, X(-30.85), Y(35.5), BT + 0.8, P["plastic"])
kit.part_anchor("usb", X(-26.0), Y(35.5), BT + 4.0)
kit.box("dc_jack", 29.84 - 16.51, 9.53 - 0.64, 11.0, X((-29.84 - 16.51) / 2), Y((0.64 + 9.53) / 2), BT, P["plastic"], 0.4)
kit.part_anchor("jack", X(-23.0), Y(5.08), BT + 11.6)
kit.box("ra4m1", 10.0, 10.0, 1.4, X(18.0), Y(14.0), BT, P["ic"], 0.1)
for k in range(16):
    for s in (-1, 1):
        kit.box("lqfp_leg", 0.25, 1.0, 0.15, X(18.0) - 3.75 + k * 0.5, Y(14.0) + s * 5.5, BT, P["tin"])
        kit.box("lqfp_leg", 1.0, 0.25, 0.15, X(18.0) + s * 5.5, Y(14.0) - 3.75 + k * 0.5, BT, P["tin"])
kit.text("RA4M1", 1.4, X(18.0), Y(14.0), BT + 1.42, P["silk"])
kit.part_anchor("mcu", X(18.0), Y(14.0), BT + 2.4)
kit.box("reset_btn", 3.0, 4.0, 1.6, X(-22.0), Y(45.7), BT, P["steel"], 0.2)
kit.part_anchor("reset", X(-22.0), Y(45.7), BT + 2.4)
kit.box("buck", 3.0, 3.0, 1.0, X(-8.0), Y(6.0), BT, P["ic"], 0.05)
kit.box("inductor", 4.0, 4.0, 2.0, X(-2.5), Y(6.0), BT, P["plastic"], 0.3)
kit.part_anchor("regulator", X(-5.0), Y(6.0), BT + 3.0)
for i, (txt, m) in enumerate((("L", P["amber"]), ("TX", P["amber"]), ("RX", P["amber"]))):
    kit.box(f"led_{txt}", 1.6, 0.8, 0.6, X(4.5), Y(41.5 - i * 2.2), BT, m, 0.05)
kit.part_anchor("leds", X(4.5), Y(39.3), BT + 1.0)
for r in range(3):
    for c in range(2):
        kit.box("icsp", 2.5, 2.5, 2.5, X(35.0 + c * 2.54), Y(21.6 + r * 2.54), BT, P["plastic"], 0.15)
        kit.box("icsp_pin", 0.64, 0.64, 8.5, X(35.0 + c * 2.54), Y(21.6 + r * 2.54), BT, P["gold"], 0.06)
kit.part_anchor("icsp", X(36.3), Y(24.1), BT + 8.8)
kit.text("UNO R4", 3.6, X(18.0), Y(30.0), BT + 0.02, P["silk"])
kit.export()
'''
r4.update(name="Arduino UNO R4 Minima",
          summary="The UNO reborn with a 32-bit Renesas RA4M1 at 48 MHz: same shape, same 5 V pins and shields, 8 times the memory, a DAC and USB-C.",
          specs=[["Microcontroller", "Renesas RA4M1 (Arm Cortex-M4), 48 MHz"], ["Flash / SRAM / EEPROM", "256 kB / 32 kB / 8 kB"], ["Logic level", "5 V"],
                 ["Power in", "USB-C 5 V, or 6-24 V on VIN / the jack"], ["Pin current", "8 mA per GPIO"], ["Extras", "12-bit DAC, CAN, op-amp, RTC"]],
          parts=[part("mcu", "Renesas RA4M1", "A 32-bit Arm Cortex-M4 with native USB, so there is no separate USB-serial chip."),
                 part("usb", "USB-C", "Power and programming; the board appears as a native USB device."),
                 part("jack", "DC barrel jack", "6 to 24 V input."),
                 part("regulator", "Buck regulator", "A switching regulator, so higher input voltages waste far less heat than on the R3."),
                 part("reset", "Reset button", "Double-tap to force the bootloader if an upload gets stuck."),
                 part("leds", "L, TX, RX LEDs", "L follows pin 13."),
                 part("icsp", "ICSP header", "Carries SPI for shields that use it.")],
          gotchas=["GPIO pins only handle 8 mA, far less than the R3's 20 mA. LEDs need bigger resistors or a driver.",
                   "Libraries that poke AVR registers directly do not work on the RA4M1.",
                   "Serial is the USB port; D0/D1 are Serial1.",
                   "Double-tap reset if an upload fails and the port disappears."],
          model_notes="Board outline and header positions are the UNO R3 layout (KiCad footprint), which the R4 keeps. Chips, USB-C and small parts are placed approximately.",
          sources=[S("Arduino UNO R4 Minima datasheet (ABX00080)", "https://docs.arduino.cc/resources/datasheets/ABX00080-datasheet.pdf", "microcontroller, memory, power, 8 mA GPIO limit, DAC"),
                   kicad("Module.pretty/Arduino_UNO_R3.kicad_mod", "header pad positions (same layout)")],
          code=dict(title="DAC sine wave on A0", fqbn="arduino:renesas_uno:minima", libraries=[]))
r4.pop("id")
emit("arduino-uno-r4-minima", r4_build, r4, "dac_sine", """
// UNO R4 Minima: a real analog sine wave from the 12-bit DAC on A0.
// Wiring: A0 -> scope or a speaker through a capacitor; GND -> GND

void setup() {
  analogWriteResolution(12);
}

void loop() {
  for (int i = 0; i < 360; i += 4) {
    analogWrite(A0, 2048 + 2000 * sin(i * PI / 180.0));
    delayMicroseconds(200);
  }
}
""")

# ------------------------------------------------------------------ Nano Every
nano = base("arduino-nano")
ev = copy.deepcopy(nano)
for p in ev["pins"]:
    if p["id"] in ("A6", "A7"):
        p.update(kind="analog", warn=False, text=f"Analog input {p['id'][1]}.", tags=[f"ADC{p['id'][1]}"])
setp(ev["pins"], "D0", text="RX of Serial1. USB goes through a separate chip (an ATSAMD11), so Serial is USB and D0/D1 are Serial1.", tags=["Serial1 RX"], kind="gpio")
setp(ev["pins"], "D1", text="TX of Serial1.", tags=["Serial1 TX"], kind="gpio")
# On the ATmega4809 the default SPI chip select is D8 (PIN_SPI_SS = 8 in the megaAVR core), not D10 as on the classic Nano.
setp(ev["pins"], "D10", tags=["PWM"])
setp(ev["pins"], "D8", tags=["SPI SS"])
setp(ev["pins"], "VIN", text="Input to the onboard regulator (see the datasheet's power tree for the allowed range).", tags=["regulated to 5 V"])
NANO_GREEN = 'kit.mat("pcb_nano_green", (0.0, 0.25, 0.20), 0, .5)'   # the classic Nano is teal-green (W1 review); the Every and ESP32 boards keep the blue
ev_build = head_of(src("arduino-nano"), "# mini-B USB").replace(NANO_GREEN, 'P["pcb_blue"]') + '''
# Nano Every: micro-USB, ATmega4809 and an ATSAMD11 USB bridge (approximate placement)
kit.box("usb_micro", 7.5, 5.6, 2.6, 19.6, 0, BT, P["steel"], 0.15)
kit.part_anchor("usb", 19.0, 0, BT + 3.6)
kit.box("atmega4809", 7.0, 7.0, 1.0, 3.5, 0, BT, P["ic"], 0.05)
kit.text("4809", 1.4, 3.5, 0, BT + 1.02, P["silk"])
kit.part_anchor("mcu", 3.5, 0, BT + 1.6)
kit.box("samd11", 3.0, 3.0, 0.8, 11.5, -3.5, BT, P["ic"], 0.05)
kit.part_anchor("usbchip", 11.5, -3.5, BT + 1.4)
kit.box("reset_btn", 3.0, 3.6, 1.6, -6.0, 0, BT, P["steel"], 0.15)
kit.part_anchor("reset", -6.0, 0, BT + 2.6)
for j, (m, t) in enumerate(((P["amber"], "L"), (P["green"], "PWR"))):
    kit.box(f"led_{t}", 1.6, 0.8, 0.6, -10.5, 1.5 - j * 2.5, BT, m, 0.05)
kit.part_anchor("leds", -10.5, 0, BT + 1.2)
kit.box("regulator", 3.0, 3.0, 1.0, -13.5, -3.0, BT, P["ic"], 0.05)
kit.part_anchor("regulator", -13.5, -3.0, BT + 1.8)
kit.text("NANO EVERY", 1.6, -8.0, -4.6, BT + 0.02, P["silk"])
kit.export()
'''
ev.update(name="Arduino Nano Every",
          summary="The Nano's modern successor in the same footprint: a faster ATmega4809 with more memory, still 5 V and still drop-in for Nano projects.",
          specs=[["Microcontroller", "ATmega4809, up to 20 MHz"], ["Flash / SRAM / EEPROM", "48 kB / 6 kB / 256 B"], ["USB bridge", "ATSAMD11 (Cortex-M0+)"], ["Logic level", "5 V"], ["Pins", "30, Nano layout"]],
          parts=[part("mcu", "ATmega4809", "The main AVR microcontroller (the 'megaAVR 0-series')."),
                 part("usbchip", "ATSAMD11", "A small Arm chip acting as the USB-to-serial bridge and programmer."),
                 part("usb", "Micro-USB", "Power and programming."),
                 part("reset", "Reset button", "Restarts the sketch."),
                 part("leds", "L and power LEDs", "L follows pin 13."),
                 part("regulator", "Regulator", "Makes 5 V from VIN.")],
          gotchas=["Code that writes AVR registers for the ATmega328P (ports, timers) needs changes for the 4809.",
                   "Install the 'Arduino megaAVR Boards' core to compile for it.",
                   "Serial is the USB port; D0/D1 are Serial1."],
          model_notes="Board outline, holes and pin rows follow the classic Nano (Arduino drawing and KiCad footprint), which the Every keeps. Chips and small parts are placed approximately.",
          sources=[S("Arduino Nano Every datasheet (ABX00028)", "https://docs.arduino.cc/resources/datasheets/ABX00028-datasheet.pdf", "microcontroller, memory, USB bridge, power tree"),
                   kicad("Module.pretty/Arduino_Nano.kicad_mod", "pad positions (same layout)")],
          code=dict(title="Blink and read A0", fqbn="arduino:megaavr:nona4809", libraries=[]))
ev.pop("id")
emit("arduino-nano-every", ev_build, ev, "every_blink", """
// Nano Every: blink the L LED and print A0.

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(LED_BUILTIN, !digitalRead(LED_BUILTIN));
  Serial.println(analogRead(A0));
  delay(500);
}
""")

# ------------------------------------------------------------------ Nano ESP32
esp = copy.deepcopy(nano)
P3 = "3.3 V logic: do not connect 5 V signals."
for p in esp["pins"]:
    if p["id"].startswith(("D", "A")) and p["id"] not in ("AREF",):
        p["text"] = re.sub(r"5 V logic\. Keep it under 20 mA \(40 mA absolute\) and use a resistor with LEDs\.", P3, p["text"])
        p["text"] = p["text"].replace("(0 to 1023 for 0 to 5 V)", "(12-bit, 0 to 3.3 V)")
        if p["id"] in ("A6", "A7"):
            p.update(kind="analog", warn=False, text=f"Analog input {p['id'][1]}. {P3}", tags=[f"A{p['id'][1]}"])
setp(esp["pins"], "D0", text="RX of Serial0 (UART). USB is native on the ESP32-S3, so it does not share this pin. " + P3, kind="gpio", tags=["RX"])
setp(esp["pins"], "D1", text="TX of Serial0 (UART). " + P3, kind="gpio", tags=["TX"])
setp(esp["pins"], "AREF", id="B0", name="B0 (BOOT0)", kind="ctl", text="Boot mode pin 0 (takes AREF's place). Used to force the bootloader; leave it alone normally.", tags=["boot"])
setp(esp["pins"], "5V", id="VBUS", name="VBUS", text="5 V from the USB-C port (only when USB is plugged in).", tags=["USB 5 V"], volts=5.0)
setp(esp["pins"], "RESET_2", id="B1", name="B1 (BOOT1)", kind="ctl", text="Boot mode pin 1 (takes this RST's place on the Nano ESP32).", tags=["boot"])
setp(esp["pins"], "VIN", text="Input, 6 to 21 V, to the onboard buck converter.", tags=["6-21 V"])
setp(esp["pins"], "3V3", text="3.3 V from the buck converter, the board's logic supply.")
esp_build = head_of(src("arduino-nano"), "# mini-B USB").replace(NANO_GREEN, 'P["pcb_blue"]').replace('"AREF", ', '"B0", ').replace('"5V", "RESET_2"', '"VBUS", "B1"') + '''
# Nano ESP32: USB-C, the u-blox NORA-W106 module (ESP32-S3) with its antenna (approximate placement)
kit.box("usb_c", 9.0, 7.4, 3.2, 19.4, 0, BT, P["steel"], 1.2)
kit.part_anchor("usb", 19.0, 0, BT + 4.0)
kit.box("nora_w106", 10.3, 14.3, 1.8, -2.0, 0, BT, P["steel"], 0.2)
kit.text("NORA-W106", 1.2, -2.0, 0, BT + 1.82, P["ic"])
kit.part_anchor("module", -2.0, 0, BT + 2.6)
kit.box("flash", 4.0, 3.0, 0.8, 8.5, -3.5, BT, P["ic"], 0.05)
kit.box("rgb_led", 1.0, 1.0, 0.5, 8.5, 3.5, BT, kit.mat("led_white", (0.9, 0.9, 0.9), 0, .3), 0.05)
kit.part_anchor("rgb", 8.5, 3.5, BT + 1.0)
kit.box("buck", 3.0, 3.0, 1.0, -13.0, -2.5, BT, P["ic"], 0.05)
kit.part_anchor("regulator", -13.0, -2.5, BT + 1.8)
kit.box("reset_btn", 3.0, 3.6, 1.6, 12.5, 4.5, BT, P["steel"], 0.15)
kit.part_anchor("reset", 12.5, 4.5, BT + 2.6)
kit.text("NANO ESP32", 1.6, -12.0, 4.6, BT + 0.02, P["silk"])
kit.export()
'''
esp["pins"] = [p for p in esp["pins"]]
esp.update(name="Arduino Nano ESP32", logic_v=3.3, max_input_v=3.3,
           summary="The Nano shape with an ESP32-S3 inside: Wi-Fi, Bluetooth LE and 3.3 V logic, programmable from the Arduino IDE or MicroPython.",
           interfaces=["Wi-Fi", "Bluetooth LE", "I2C", "SPI", "UART", "ADC", "PWM"],
           specs=[["Module", "u-blox NORA-W106 (ESP32-S3)"], ["CPU", "dual-core Xtensa LX7, up to 240 MHz"], ["Flash", "16 MB external"], ["Logic level", "3.3 V"],
                  ["Power in", "USB-C 5 V, or 6-21 V on VIN"]],
           parts=[part("module", "u-blox NORA-W106", "The ESP32-S3 with its antenna in a shielded module."),
                  part("usb", "USB-C", "Native USB on the ESP32-S3: power, programming and serial."),
                  part("rgb", "RGB LED", "A user RGB LED next to the module."),
                  part("regulator", "Buck converter", "Makes 3.3 V from VIN or USB efficiently."),
                  part("reset", "Reset button", "Double-tap to enter the bootloader.")],
           gotchas=["It is a 3.3 V board in a 5 V board's shape. 5 V sensors and shields can damage it.",
                    "Pin numbers: use the Arduino D/A names; the ESP32-S3's own GPIO numbers are different.",
                    "If an upload fails, double-tap reset to enter the bootloader."],
           model_notes="Board outline and pin rows follow the classic Nano layout (KiCad footprint), which the Nano ESP32 keeps. The module, USB-C and small parts are placed approximately.",
           sources=[S("Arduino Nano ESP32 datasheet (ABX00083)", "https://docs.arduino.cc/resources/datasheets/ABX00083-datasheet.pdf", "module, pinout (JP1/JP2), power, flash"),
                    kicad("Module.pretty/Arduino_Nano.kicad_mod", "pad positions (same layout)")],
           code=dict(title="Scan for Wi-Fi networks", fqbn="esp32:esp32:nano_nora:PinNumbers=byGPIONumber", libraries=[]))
esp.pop("id")
emit("arduino-nano-esp32", esp_build, esp, "wifi_scan", """
// Nano ESP32: list nearby Wi-Fi networks.

#include <WiFi.h>

void setup() {
  Serial.begin(115200);
  WiFi.mode(WIFI_STA);
}

void loop() {
  int n = WiFi.scanNetworks();
  for (int i = 0; i < n; i++) {
    Serial.print(WiFi.RSSI(i)); Serial.print(" dBm  "); Serial.println(WiFi.SSID(i));
  }
  Serial.println();
  delay(5000);
}
""")

# ------------------------------------------------------------------ Pico W and Pico 2
pico = base("raspberry-pi-pico")
pico["max_input_v"] = 3.3
pico_head = head_of(src("raspberry-pi-pico"), 'kit.box("rp2040"')
pw = copy.deepcopy(pico)
pw.update(name="Raspberry Pi Pico W",
          summary="The Pico with 2.4 GHz Wi-Fi and Bluetooth added by an Infineon CYW43439 chip, in exactly the same shape and pinout.",
          interfaces=pico["interfaces"] + ["Wi-Fi", "Bluetooth"],
          specs=pico["specs"] + [["Wireless", "CYW43439: 802.11n Wi-Fi, Bluetooth 5.2"]],
          parts=[part("mcu", "RP2040", "The same dual-core RP2040 as the Pico."),
                 part("wireless", "CYW43439", "The Wi-Fi and Bluetooth chip, talking to the RP2040 over SPI. It also drives the onboard LED."),
                 part("antenna", "Onboard antenna", "At the far end from USB. Keep metal and fingers away from it."),
                 part("usb", "Micro-USB", "Power and programming."),
                 part("bootsel", "BOOTSEL button", "Hold while plugging in to get the USB drive."),
                 part("flash", "2 MB flash", "Holds your program.")],
          gotchas=["The LED is on the wireless chip, not GPIO25: use LED_BUILTIN.",
                   "GPIO23, 24, 25 and 29 are used internally for the wireless chip.",
                   "Keep the antenna end clear of metal for good range."] + pico["gotchas"][:1],
          model_notes="Board outline, pin rows and holes follow the Pico datasheet drawing (same for the Pico W). Chip positions are approximate.",
          sources=[S("Raspberry Pi Pico W datasheet (PDF)", "https://datasheets.raspberrypi.com/picow/pico-w-datasheet.pdf", "wireless chip, internal GPIO use, LED, mechanical")] + pico["sources"],
          code=dict(title="Blink (the LED is on the Wi-Fi chip)", fqbn="rp2040:rp2040:rpipicow", libraries=[]))
pw.pop("id")
emit("raspberry-pi-pico-w", pico_head + '''
kit.box("rp2040", 7.0, 7.0, 0.9, 0, -1.0, BT, P["ic"], 0.05)
kit.text("RP2040", 1.1, 0, -1.0, BT + 0.92, P["silk"])
kit.part_anchor("mcu", 0, -1.0, BT + 1.5)
kit.box("flash", 5.3, 5.3, 1.6, 0, 8.0, BT, P["ic"], 0.05)
kit.part_anchor("flash", 0, 8.0, BT + 2.2)
kit.box("bootsel", 3.6, 3.6, 1.4, -3.4, 16.5, BT, P["steel"], 0.15)
kit.cyl("bootsel_cap", 1.2, 0.7, -3.4, 16.5, BT + 1.4, P["white"], 24)
kit.part_anchor("bootsel", -3.4, 16.5, BT + 2.6)
kit.box("cyw43439", 8.0, 7.0, 1.2, 0, -12.5, BT, P["steel"], 0.1)
kit.part_anchor("wireless", 0, -12.5, BT + 2.0)
for k in range(5):
    kit.box("antenna_trace", 12.0 - k * 1.5, 0.4, 0.03, 0, -19.0 - k * 0.9, BT, P["gold"])
kit.part_anchor("antenna", 0, -21.0, BT + 0.8)
kit.text("Pico W", 1.4, 0, 3.0, BT + 0.02, P["silk"])
kit.export()
''', pw, "blink_w", """
// Pico W: blink the onboard LED (driven by the CYW43439 Wi-Fi chip).

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
}

void loop() {
  digitalWrite(LED_BUILTIN, HIGH); delay(300);
  digitalWrite(LED_BUILTIN, LOW);  delay(300);
}
""")

p2 = copy.deepcopy(pico)
for p in p2["pins"]:
    if p["id"].startswith("GP"):
        n = int(p["id"][2:])
        p["tags"] = [t for t in p["tags"] if t.startswith(("pin", "ADC"))]
        p["text"] = p["text"].replace("Drive strength is 4 mA by default (up to 12 mA if configured), so use a transistor for anything hungry.", "Use a transistor for anything that needs real current.")
p2.update(name="Raspberry Pi Pico 2",
          summary="The second-generation Pico: an RP2350 with two Arm Cortex-M33 (or RISC-V Hazard3) cores at 150 MHz, 520 kB of RAM and 4 MB of flash, same shape and pinout.",
          specs=[["Chip", "RP2350A: 2 x Cortex-M33 or 2 x Hazard3 RISC-V, up to 150 MHz"], ["RAM / flash", "520 kB / 4 MB"], ["GPIO", "26 broken out"], ["Board", "51 x 21 mm, Pico layout"]],
          parts=[part("mcu", "RP2350", "Arm Cortex-M33 and RISC-V Hazard3 cores on one chip: you pick which pair runs."),
                 part("flash", "4 MB flash", "Twice the Pico's flash."),
                 part("usb", "Micro-USB", "Power and programming."),
                 part("bootsel", "BOOTSEL button", "Hold while plugging in for the USB drive."),
                 part("smps", "Buck-boost regulator", "Same 1.8-5.5 V input range as the Pico.")],
          gotchas=["Code and UF2 files built for the RP2040 do not run on it; rebuild for the RP2350.",
                   "Pin functions mostly match the Pico, but check the RP2350 datasheet for peripheral details.",
                   "GPIO are 3.3 V logic."],
          model_notes="Board outline, pin rows and holes follow the Pico layout, which the Pico 2 keeps. Chip positions are approximate.",
          sources=[S("Raspberry Pi Pico 2 datasheet (PDF)", "https://datasheets.raspberrypi.com/pico/pico-2-datasheet.pdf", "RP2350 cores and speed, RAM, flash, layout")] + pico["sources"][2:],
          code=dict(title="Blink and read ADC0", fqbn="rp2040:rp2040:rpipico2", libraries=[]))
p2.pop("id")
emit("raspberry-pi-pico-2", pico_head + '''
kit.box("rp2350", 7.0, 7.0, 0.9, 0, -4.5, BT, P["ic"], 0.05)
kit.text("RP2350", 1.1, 0, -4.5, BT + 0.92, P["silk"])
kit.part_anchor("mcu", 0, -4.5, BT + 1.5)
kit.box("flash", 5.3, 5.3, 1.6, 0, -13.5, BT, P["ic"], 0.05)
kit.part_anchor("flash", 0, -13.5, BT + 2.2)
kit.box("bootsel", 3.6, 3.6, 1.4, -3.4, 13.8, BT, P["steel"], 0.15)
kit.cyl("bootsel_cap", 1.2, 0.7, -3.4, 13.8, BT + 1.4, P["white"], 24)
kit.part_anchor("bootsel", -3.4, 13.8, BT + 2.6)
kit.box("smps", 3.0, 3.0, 1.0, 3.6, 13.0, BT, P["ic"], 0.05)
kit.box("inductor", 3.0, 3.0, 1.5, 3.6, 9.2, BT, P["plastic"], 0.3)
kit.part_anchor("smps", 3.6, 11.0, BT + 2.0)
kit.text("Pico 2", 1.4, 0, -9.6, BT + 0.02, P["silk"])
kit.export()
''', p2, "blink_adc2", (COMP / "raspberry-pi-pico" / "code" / "blink_adc" / "blink_adc.ino").read_text(encoding="utf-8").replace("Raspberry Pi Pico (arduino-pico core)", "Raspberry Pi Pico 2 (arduino-pico core)"))

# ------------------------------------------------------------------ Raspberry Pi Zero 2 W
HDR = {1: "3V3", 2: "5V", 3: "GPIO2", 4: "5V", 5: "GPIO3", 6: "GND", 7: "GPIO4", 8: "GPIO14", 9: "GND", 10: "GPIO15",
       11: "GPIO17", 12: "GPIO18", 13: "GPIO27", 14: "GND", 15: "GPIO22", 16: "GPIO23", 17: "3V3", 18: "GPIO24", 19: "GPIO10", 20: "GND",
       21: "GPIO9", 22: "GPIO25", 23: "GPIO11", 24: "GPIO8", 25: "GND", 26: "GPIO7", 27: "ID_SD", 28: "ID_SC", 29: "GPIO5", 30: "GND",
       31: "GPIO6", 32: "GPIO12", 33: "GPIO13", 34: "GND", 35: "GPIO19", 36: "GPIO16", 37: "GPIO26", 38: "GPIO20", 39: "GND", 40: "GPIO21"}
ALT = {2: "I2C1 SDA", 3: "I2C1 SCL", 14: "UART TX", 15: "UART RX", 10: "SPI0 MOSI", 9: "SPI0 MISO", 11: "SPI0 SCLK", 8: "SPI0 CE0", 7: "SPI0 CE1",
       12: "PWM0", 13: "PWM1", 18: "PWM0 / PCM CLK", 19: "PWM1 / PCM FS", 4: "GPCLK0"}
zpins = []
for n, nm in HDR.items():
    pid = f"P{n}"
    tags = [f"pin {n}"]
    if nm == "3V3":
        zpins.append(pin(pid, "3V3", "power", "3.3 V supply out, shared with the board. Small loads only.", tags, volts=3.3))
    elif nm == "5V":
        zpins.append(pin(pid, "5V", "power", "5 V straight from the USB power input. Never connect it to a GPIO.", tags, volts=5.0))
    elif nm == "GND":
        zpins.append(pin(pid, "GND", "gnd", "Ground.", tags))
    elif nm.startswith("ID_"):
        zpins.append(pin(pid, nm, "nc", "Reserved for a HAT's ID EEPROM. Leave unconnected unless you are adding one.", tags))
    else:
        g = int(nm[4:])
        if g in ALT:
            tags.append(ALT[g])
        zpins.append(pin(pid, nm, "gpio", f"{nm} (BCM numbering): 3.3 V logic and NOT 5 V tolerant. A 5 V signal here can destroy the processor.", tags))
zero = dict(name="Raspberry Pi Zero 2 W", category="board", logic_v=3.3, max_input_v=3.3,
            summary="A full Linux computer the size of a stick of gum: a quad-core 1 GHz Arm with 512 MB of RAM, Wi-Fi, Bluetooth and the standard 40-pin GPIO header.",
            interfaces=["Wi-Fi", "Bluetooth", "I2C", "SPI", "UART", "PWM"], camera=[40, 70, 60],
            specs=[["SoC", "RP3A0: Broadcom BCM2710A1, 4 x Cortex-A53 at 1 GHz"], ["RAM", "512 MB LPDDR2"], ["Wireless", "2.4 GHz Wi-Fi, Bluetooth"],
                   ["GPIO", "40-pin header (unpopulated), 3.3 V"], ["Board", "65 x 30 mm, holes 58 x 23 mm apart"]],
            pins=zpins,
            parts=[part("soc", "RP3A0", "A system-in-package with the quad-core processor and 512 MB of RAM stacked inside."),
                   part("sd", "microSD slot", "The operating system lives on the card."),
                   part("hdmi", "Mini HDMI", "Video out."),
                   part("usb", "Micro-USB (data, OTG)", "For a keyboard or other USB devices, through an adapter."),
                   part("power", "Micro-USB (power)", "5 V power input, 2.5 A supply recommended."),
                   part("wifi", "Wireless", "Wi-Fi and Bluetooth chip with a PCB antenna.")],
            gotchas=["GPIO are 3.3 V only and have no protection. 5 V signals (an HC-SR04 echo, a 5 V Arduino) destroy them.",
                     "It runs Linux: no analog inputs, and timing is not real-time. Use a microcontroller for those jobs.",
                     "The header is unpopulated: solder a 2x20 header (or buy the WH version).",
                     "Shut it down properly before pulling power, or the SD card can be corrupted."],
            model_notes="Board size, hole positions, header position and connector positions follow the Raspberry Pi Zero 2 W mechanical drawing; the header pinout follows the Raspberry Pi 40-pin GPIO assignment. Chip shapes are approximate.",
            sources=[S("Raspberry Pi Zero 2 W mechanical drawing (PDF)", "https://datasheets.raspberrypi.com/rpizero2/raspberry-pi-zero-2-w-mechanical-drawing.pdf", "board size, holes, header and connector positions"),
                     S("Raspberry Pi Zero 2 W product brief (PDF)", "https://datasheets.raspberrypi.com/rpizero2/raspberry-pi-zero-2-w-product-brief.pdf", "processor, memory, wireless, header"),
                     S("Raspberry Pi 4 datasheet, 5.1 GPIO interface (PDF)", "https://datasheets.raspberrypi.com/rpi4/raspberry-pi-4-datasheet.pdf", "40-pin header pin assignment (same on all 40-pin Pis)")],
            code=dict(title="Blink an LED with gpiozero", fqbn="python", libraries=[]))
zero_build = '''
"""Raspberry Pi Zero 2 W. Units: mm. 65 x 30 mm board, holes 3.5 mm from each edge, 40-pin header centred
32.5 mm from the left edge with its centre line 3.5 mm from the top, connectors at 12.4, 41.4 and 54 mm along
the bottom edge (Raspberry Pi mechanical drawing). Chip shapes approximate."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.0
W, H = 65.0, 30.0
fam.board(W, H, BT, (0.02, 0.3, 0.1), [(-W / 2 + 3.5, H / 2 - 3.5), (W / 2 - 3.5, H / 2 - 3.5), (-W / 2 + 3.5, -H / 2 + 3.5), (W / 2 - 3.5, -H / 2 + 3.5)], hole_r=1.375)
X0 = -W / 2 + 32.5 - 9.5 * 2.54
YC = H / 2 - 3.5
for n in range(1, 41):
    col = (n - 1) // 2
    inner = (n % 2 == 1)
    x = X0 + col * 2.54
    y = YC - 1.27 if inner else YC + 1.27
    kit.cyl("pad", 0.8, 0.04, x, y, BT, P["gold"], 20)
    kit.drill  # header holes are unpopulated on the Zero 2 W
    ly = y - 4.0 - (3.0 if col % 2 else 0) if inner else y + 3.0 + (3.0 if col % 2 else 0)
    kit.pin_anchor(f"P{n}", x, ly, BT + 0.6)
kit.box("rp3a0", 14.0, 14.0, 1.3, -6.0, -1.0, BT, P["ic"], 0.1)
kit.text("RP3A0", 1.6, -6.0, -1.0, BT + 1.32, P["silk"])
kit.part_anchor("soc", -6.0, -1.0, BT + 2.2)
kit.box("wifi_can", 9.0, 9.0, 1.3, 11.0, -1.0, BT, P["steel"], 0.1)
kit.part_anchor("wifi", 11.0, -1.0, BT + 2.2)
kit.box("sd_slot", 12.0, 11.5, 1.4, -W / 2 + 6.0, -1.0, BT, P["steel"], 0.1)
kit.part_anchor("sd", -W / 2 + 6.0, -1.0, BT + 2.4)
for nm, x, w in (("hdmi", 12.4, 11.2), ("usb", 41.4, 8.0), ("power", 54.0, 8.0)):
    kit.box(nm, w, 6.0, 3.0, -W / 2 + x, -H / 2 + 2.6, BT, P["steel"], 0.3)
    kit.part_anchor(nm, -W / 2 + x, -H / 2 + 2.6, BT + 4.0)
kit.box("camera_conn", 3.0, 17.0, 1.5, W / 2 - 2.0, -1.0, BT, P["plastic"], 0.1)
kit.text("Raspberry Pi Zero 2 W", 1.5, -14.0, 7.6, BT + 0.02, P["silk"])
kit.export()
'''
emit("raspberry-pi-zero-2w", zero_build, zero, "blink_gpiozero", """
# Raspberry Pi Zero 2 W: blink an LED on GPIO17 (header pin 11) with gpiozero.
# Wiring: pin 11 (GPIO17) -> 330 Ohm -> LED anode; LED cathode -> pin 9 (GND)
# Run with: python3 blink.py

from signal import pause
from gpiozero import LED

led = LED(17)
led.blink(on_time=0.5, off_time=0.5)
pause()
""", ext="py")
print("boards batch written")
