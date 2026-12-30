"""Batch digital_6: ATtiny2313A (DIP-20), ATtiny1614 (SOIC-14), ATtiny412 (SOIC-8), ATmega8A (DIP-28),
ATmega168A (DIP-28), ATmega644P and ATmega1284P (DIP-40).
Pin numbers: the Pinout / Pin Configurations figure of each Microchip datasheet (rendered and read; the DIP right-hand
column counts upward). ATmega644P and ATmega1284P share one datasheet (DS40002070A) and one pinout figure."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import batch_analog_5 as ba
from batch_analog_5 import P, W, S, ic, note_sketch, UNO
import batch_digital_3  # noqa: F401  (sets the KiCad footprint folder)

MCH = ba.MCH
ba.DIPFP[20] = "Package_DIP.pretty/DIP-20_W7.62mm.kicad_mod"
ba.DIPFP[28] = "Package_DIP.pretty/DIP-28_W7.62mm.kicad_mod"
ba.DIPFP[40] = "Package_DIP.pretty/DIP-40_W15.24mm.kicad_mod"
ba.SMDFP["SOIC-14"] = ("Package_SO.pretty/SOIC-14_3.9x8.7mm_P1.27mm", (3.9, 8.65, 1.6))


def io(n, pid, name, alts, extra=""):
    return P(n, pid, name, "io", f"Port pin {pid}. Alternate functions: {alts}. {extra}".strip(), drives_v="vcc")


def vcc(n, lo, pid="VCC", pname="VCC", text=None):
    return P(n, pid, pname, "power", text or f"Supply, {lo:g} V to 5.5 V (datasheet features). The usable top clock depends on the voltage. Put 100 nF at the pin.", accepts=[lo, 5.5])


def gnd(n, pid="GND"):
    return P(n, pid, "GND", "gnd", "Ground.")


BLINK_G = '''// {title}
// Blink an LED. {pinnote}
// Wiring: VCC -> 5V, GND -> GND, LED + 330 Ohm resistor on the pin named above, a 10 kOhm pull-up from RESET to VCC.
// The chip needs a bootloader or an ISP programmer ({prog}).

const int LED = {led};

void setup() {{
  pinMode(LED, OUTPUT);
}}

void loop() {{
  digitalWrite(LED, HIGH);
  delay(500);
  digitalWrite(LED, LOW);
  delay(500);
}}
'''

BLINK_REG = '''// {title}
// Blink an LED on PB0 (physical pin 1) with direct port registers: this works with any AVR core, including MightyCore.
// Wiring: VCC and AVCC -> 5V, both GND -> GND, LED + 330 Ohm resistor on PB0, a 10 kOhm pull-up from RESET to VCC.
// The chip needs a bootloader or an ISP programmer. This sketch is checked against the Uno core as a stand-in for the build.

void setup() {{
  DDRB |= _BV(PB0);             // PB0 as output
}}

void loop() {{
  PORTB ^= _BV(PB0);            // toggle
  delay(500);
}}
'''


def run():
    # ------------------------------------------------------------ ATmega8A / ATmega168A (PDIP-28)
    def m28(vlo, part):
        p = [P(1, "PC6", "RESET (PC6)", "ctl", "Reset, active low, and port pin PC6 when the reset fuse is off. Needs a 10 kOhm pull-up to VCC."),
             io(2, "PD0", "PD0", "RXD (UART receive)"), io(3, "PD1", "PD1", "TXD (UART transmit)"),
             io(4, "PD2", "PD2", "INT0"), io(5, "PD3", "PD3", "INT1"), io(6, "PD4", "PD4", "XCK / T0"),
             vcc(7, vlo), gnd(8, "GND8"),
             P(9, "PB6", "XTAL1 (PB6)", "lead", "Crystal or clock connection (XTAL1/TOSC1); port pin PB6 when the internal oscillator is used."),
             P(10, "PB7", "XTAL2 (PB7)", "lead", "Crystal connection (XTAL2/TOSC2); port pin PB7 when the internal oscillator is used."),
             io(11, "PD5", "PD5", "T1"), io(12, "PD6", "PD6", "AIN0"), io(13, "PD7", "PD7", "AIN1"),
             io(14, "PB0", "PB0", "ICP1"), io(15, "PB1", "PB1", "OC1A (PWM)"), io(16, "PB2", "PB2", "SS / OC1B (PWM)"),
             io(17, "PB3", "PB3", "MOSI / OC2 (PWM)"), io(18, "PB4", "PB4", "MISO"), io(19, "PB5", "PB5", "SCK"),
             P(20, "AVCC", "AVCC", "power", "Supply for the ADC. Connect it to VCC (through a low-pass filter if you want a quiet ADC).", accepts=[vlo, 5.5]),
             P(21, "AREF", "AREF", "analog", "Analog reference for the ADC. Put 100 nF to ground when using the AVCC reference."),
             gnd(22, "GND22")]
        for i in range(6):
            p.append(io(23 + i, f"PC{i}", f"PC{i}", f"ADC{i}" + (" / SDA" if i == 4 else " / SCL" if i == 5 else "")))
        return p

    ic("atmega8a", "ATmega8A (DIP-28)", "DIP-28", m28(2.7, "8A"), "ATMEGA8A", "Microchip",
       "The older, smaller sibling of the ATmega328P: 8 KB of flash, 1 KB of RAM and 23 I/O lines in a breadboard package. A 2.7 V to 5.5 V part with a 16 MHz top speed.",
       [["Flash / EEPROM / SRAM", "8 KB / 512 bytes / 1 KB (datasheet features)"], ["Supply", "2.7 V to 5.5 V (datasheet features)"],
        ["Clock", "0 to 16 MHz (datasheet features)"], ["I/O lines", "23 (datasheet features)"], ["ADC", "6 channels, 10-bit in the PDIP package (datasheet features)"]],
       ["The ATmega8A has the same pin order as the ATmega328P but fewer features (three PWM channels, where the 328P family has six): Uno sketches that use the missing timers do not run on it.",
        "It tops out at 16 MHz and needs 2.7 V or more: it does not run below that.",
        "Connect VCC (pin 7), AVCC (pin 20) and both GND pins (8 and 22).",
        "A blank chip has no bootloader: program it over ISP, or burn a bootloader first."],
       [S("Microchip ATmega8A datasheet DS40001974B (PDF)", MCH + "ATmega8A-Data-Sheet-DS40001974B.pdf", "pinout figure 1-1 (PDIP, page 9), features (memory, supply, speed, page 1-2)")],
       "Blink an LED", "atmega8a_blink",
       BLINK_G.format(title="ATmega8A bare chip: blink", pinnote="Pin 19 (PB5, Arduino pin 13) drives the LED.", prog="Arduino as ISP", led=13),
       "An AVR CPU, 8 KB of flash, 1 KB of RAM and the timers and serial peripherals.", interfaces=("UART", "I2C", "SPI", "ADC", "PWM"), logic_v=5.0,
       note="Pin numbers from the PDIP drawing of the datasheet (rendered).")
    patch_fqbn("atmega8a", "arduino:avr:atmegang:cpu=atmega8")

    ic("atmega168a", "ATmega168A (DIP-28)", "DIP-28", m28(1.8, "168A"), "ATMEGA168A", "Microchip",
       "The 16 KB, 1 KB RAM member of the ATmega328P family, with the same 28-pin DIP pinout. It is the chip on the old Arduino Diecimila and NG.",
       [["Flash / EEPROM / SRAM", "16 KB flash, 512 bytes EEPROM, 1 KB SRAM (third of the 4/8/16/32 KB family in the datasheet features)"],
        ["Supply", "1.8 V to 5.5 V (datasheet features)"], ["Clock", "0 to 4 MHz at 1.8 V, 10 MHz at 2.7 V, 20 MHz at 4.5 V to 5.5 V (datasheet features)"],
        ["ADC", "6 channels, 10-bit in the SPDIP package (datasheet features)"]],
       ["Its pins are identical to the ATmega328P DIP-28, so a 328P circuit can take a 168A, but the sketch must fit in 16 KB and use the matching board settings.",
        "Connect VCC (pin 7), AVCC (pin 20) and both GND pins (8 and 22).",
        "A blank chip has no bootloader: program it over ISP.",
        "At 5 V it can run at 16 MHz with a crystal; on the internal 8 MHz oscillator the fuses must be set first."],
       [S("Microchip ATmega48A/PA/88A/PA/168A/PA/328/P datasheet DS40002061B (PDF)", MCH + "ATmega48A-PA-88A-PA-168A-PA-328-P-DS-DS40002061B.pdf", "pinout (PDIP, page 12), features (memory sizes, supply, speed grades)")],
       "Blink an LED", "atmega168a_blink",
       BLINK_G.format(title="ATmega168A bare chip: blink", pinnote="Pin 19 (PB5, Arduino pin 13) drives the LED.", prog="Arduino as ISP", led=13),
       "An AVR CPU, 16 KB of flash, 1 KB of RAM and the timers and serial peripherals.", interfaces=("UART", "I2C", "SPI", "ADC", "PWM"), logic_v=5.0,
       note="Pin numbers match the ATmega328P PDIP pinout in the same datasheet family.")
    patch_fqbn("atmega168a", "arduino:avr:atmegang:cpu=atmega168")

    # ------------------------------------------------------------ ATmega644P / ATmega1284P (PDIP-40)
    def m40():
        p = []
        for i, alt in enumerate(["XCK0 / T0 / PCINT8", "CLKO / T1 / PCINT9", "INT2 / AIN0 / PCINT10", "OC0A / AIN1 / PCINT11",
                                 "OC0B / SS / PCINT12", "ICP3 / MOSI / PCINT13", "OC3A / MISO / PCINT14", "OC3B / SCK / PCINT15"]):
            p.append(io(1 + i, f"PB{i}", f"PB{i}", alt))
        p += [P(9, "RESET", "RESET", "ctl", "Reset, active low. Needs a 10 kOhm pull-up to VCC."), vcc(10, 1.8), gnd(11, "GND11"),
              P(12, "XTAL2", "XTAL2", "lead", "Crystal connection."), P(13, "XTAL1", "XTAL1", "lead", "Crystal or clock connection.")]
        for i, alt in enumerate(["RXD0 / T3 / PCINT24", "TXD0 / PCINT25", "RXD1 / INT0 / PCINT26", "TXD1 / INT1 / PCINT27",
                                 "XCK1 / OC1B / PCINT28", "OC1A / PCINT29", "ICP1 / OC2B / PCINT30", "OC2A / PCINT31"]):
            p.append(io(14 + i, f"PD{i}", f"PD{i}", alt))
        for i, alt in enumerate(["SCL / PCINT16", "SDA / PCINT17", "TCK / PCINT18", "TMS / PCINT19", "TDO / PCINT20", "TDI / PCINT21",
                                 "TOSC1 / PCINT22", "TOSC2 / PCINT23"]):
            p.append(io(22 + i, f"PC{i}", f"PC{i}", alt))
        p += [P(30, "AVCC", "AVCC", "power", "Supply for the ADC: connect it to VCC (within 0.3 V of it).", accepts=[1.8, 5.5]), gnd(31, "GND31"),
              P(32, "AREF", "AREF", "analog", "Analog reference for the ADC. Put 100 nF to ground.")]
        for i in range(8):
            p.append(io(40 - i, f"PA{i}", f"PA{i}", f"ADC{i} / PCINT{i}"))
        p.sort(key=lambda x: int(x["tags"][0].split()[1]))
        return p

    for cid, nm, flash, ee, sram, ordn in (("atmega644p", "ATmega644P", "64 KB", "2 KB", "4 KB", "third"), ("atmega1284p", "ATmega1284P", "128 KB", "4 KB", "16 KB", "fourth")):
        ic(cid, f"{nm} (DIP-40)", "DIP-40", m40(), nm.upper(), "Microchip",
           f"A 40-pin AVR with {flash} of flash and {sram} of RAM: 32 I/O lines and two hardware serial ports, in a breadboard package. A popular step up from the ATmega328P (the Sanguino / MightyCore chips).",
           [["Flash / EEPROM / SRAM", f"{flash} / {ee} / {sram} ({ordn} size of the 16/32/64/128 KB family in the datasheet features: 164A/324A/644A/1284)"],
            ["Supply", "1.8 V to 5.5 V (datasheet features)"], ["Clock", "up to 20 MHz (datasheet features)"], ["I/O lines", "32 programmable (datasheet features)"],
            ["Serial", "two USARTs (datasheet features)"]],
           ["It is not on the Arduino Uno core. Use MightyCore (or the Sanguino core) for the pin names; the Uno-style pin numbers do not apply.",
            "Connect VCC (pin 10), AVCC (pin 30) and both GND pins (11 and 31).",
            "The ADC is on port A (pins 33 to 40), the opposite of the Uno where it is on port C. Pins 33 to 40 count down from PA7 to PA0.",
            "The JTAG pins (PC2 to PC5) are on by default: switch off the JTAGEN fuse to use them as normal I/O."],
           [S("Microchip ATmega164A/PA/324A/PA/644A/PA/1284/P datasheet DS40002070A (PDF)", MCH + "ATmega164A_PA-324A_PA-644A_PA-1284_P_Data-Sheet-40002070A.pdf",
              "pinout figure 1-1 (PDIP, page 11), features (memory sizes, supply, speed)")],
           "Not built here (needs MightyCore)", f"{cid}_note", note_sketch(nm, f"{nm}: install MightyCore in the Arduino IDE to build for it; the Uno core targets a different chip."),
           "An AVR CPU, flash, SRAM, EEPROM and the timers and serial peripherals.", interfaces=("UART", "I2C", "SPI", "ADC", "PWM"), logic_v=5.0,
           note="Pin numbers from the PDIP drawing (rendered); the right-hand column counts upward from pin 21.")
        from common import COMP
        bp = COMP / cid / "build.py"
        bp.write_text(bp.read_text(encoding="utf-8").replace("wide=False", "wide=True"), encoding="utf-8")
        from batch_digital_3 import patch
        patch(cid, lambda d: d.__setitem__("model_notes", d["model_notes"].replace("row spacing (7.62 mm)", "row spacing (15.24 mm, 600 mil)").replace("DIP-40_W7.62", "DIP-40_W15.24")))

    # ------------------------------------------------------------ ATtiny2313A (PDIP-20)
    p = [P(1, "PA2", "RESET (PA2)", "ctl", "Reset, active low, and port pin PA2 when the reset fuse is off. Needs a 10 kOhm pull-up to VCC; it is also the debugWIRE pin."),
         io(2, "PD0", "PD0", "RXD"), io(3, "PD1", "PD1", "TXD"), P(4, "PA1", "XTAL2 (PA1)", "lead", "Crystal connection (XTAL2); port pin PA1 otherwise."),
         P(5, "PA0", "XTAL1 (PA0)", "lead", "Crystal or clock connection (XTAL1 / CLKI); port pin PA0 otherwise."),
         io(6, "PD2", "PD2", "INT0 / XCK / CKOUT"), io(7, "PD3", "PD3", "INT1"), io(8, "PD4", "PD4", "T0"), io(9, "PD5", "PD5", "OC0B / T1"),
         gnd(10), io(11, "PD6", "PD6", "ICP"), io(12, "PB0", "PB0", "AIN0"), io(13, "PB1", "PB1", "AIN1"), io(14, "PB2", "PB2", "OC0A (PWM)"),
         io(15, "PB3", "PB3", "OC1A (PWM)"), io(16, "PB4", "PB4", "OC1B (PWM)"), io(17, "PB5", "PB5", "MOSI / DI / SDA"),
         io(18, "PB6", "PB6", "MISO / DO"), io(19, "PB7", "PB7", "SCK / USCK / SCL"), vcc(20, 1.8)]
    ic("attiny2313a", "ATtiny2313A (DIP-20)", "DIP-20", p, "ATTINY2313A", "Microchip",
       "A 20-pin AVR with 2 KB of flash, a hardware UART and 18 I/O lines. A good fit for small serial projects that outgrow the ATtiny85.",
       [["Flash", "2 KB (datasheet features)"], ["Supply", "1.8 V to 5.5 V (datasheet features)"],
        ["Clock", "0 to 4 MHz at 1.8 V, 10 MHz at 2.7 V, 20 MHz at 4.5 V to 5.5 V (datasheet features)"], ["I/O lines", "18 (datasheet features)"],
        ["Serial", "full duplex USART and a USI (datasheet features)"]],
       ["It has no hardware I2C or SPI port: the USI (pins PB5, PB6, PB7) does it in software support, and the ISP lines are the same pins.",
        "RESET is on PA2: with the reset fuse set it is not an I/O pin, so you cannot use PA2 as I/O without losing ISP programming.",
        "The ATtiny2313A and ATtiny4313 share one datasheet; this model is the 2 KB 2313A.",
        "Use ATTinyCore (board ATtiny2313(a)/4313) to program it from the Arduino IDE."],
       [S("Microchip ATtiny2313A/4313 datasheet 8246B (PDF)", MCH + "doc8246.pdf", "pinout figure 1-1 (PDIP/SOIC, page 2), features (memory, supply, speed, page 1)")],
       "Blink an LED on PB0", "attiny2313a_blink",
       BLINK_G.format(title="ATtiny2313A: blink", pinnote="PB0 (physical pin 12) drives the LED. PIN_PB0 is ATTinyCore's name for it.", prog="ISP programmer via ATTinyCore", led="PIN_PB0"),
       "An AVR CPU, 2 KB of flash, 128 bytes of SRAM, a USART and a USI.", interfaces=("UART", "PWM"), logic_v=5.0,
       note="Pin numbers from the PDIP/SOIC drawing of the datasheet (rendered).")
    patch_fqbn("attiny2313a", "ATTinyCore:avr:attinyx313:chip=2313,clock=8internal")

    # ------------------------------------------------------------ ATtiny1614 (SOIC-14) and ATtiny412 (SOIC-8)
    p = [vcc(1, 1.8, "VDD", "VDD", "Supply, 1.8 V to 5.5 V (datasheet; 20 MHz needs 4.5 V or more). Put 100 nF at the pin."),
         io(2, "PA4", "PA4", "AIN4 (ADC), SPI SS"), io(3, "PA5", "PA5", "AIN5, TCB, TCA WO5"), io(4, "PA6", "PA6", "AIN6, DAC out"), io(5, "PA7", "PA7", "AIN7"),
         io(6, "PB3", "PB3 / TOSC1", "TOSC1 (32 kHz crystal), TCA WO3, RXD"), io(7, "PB2", "PB2 / TOSC2", "TOSC2, TCA WO2, TXD"),
         io(8, "PB1", "PB1", "AIN10, SDA, TCA WO1"), io(9, "PB0", "PB0", "AIN11, SCL, TCA WO0"),
         P(10, "PA0", "PA0 / RESET / UPDI", "ctl", "UPDI programming and debug pin, also reset when the fuse is set."),
         io(11, "PA1", "PA1", "AIN1, MOSI, SDA"), io(12, "PA2", "PA2", "AIN2, MISO, SCL"), io(13, "PA3", "PA3 / EXTCLK", "AIN3, SCK, external clock input"), gnd(14)]
    ic("attiny1614", "ATtiny1614 (SOIC-14)", "SOIC-14", p, "ATTINY1614", "Microchip",
       "A modern tinyAVR 1-series chip: 16 KB of flash, 2 KB of RAM, 12 I/O lines and a one-wire UPDI programming pin, in a 14-pin SOIC.",
       [["Flash / EEPROM / SRAM", "16 KB / 256 bytes / 2 KB (datasheet introduction)"], ["Supply", "1.8 V to 5.5 V (datasheet; 0 to 5 MHz at 1.8 V, 0 to 10 MHz at 2.7 V, 20 MHz at 4.5 V)"],
        ["Clock", "up to 20 MHz (datasheet introduction)"], ["Programming", "UPDI single pin (datasheet features)"]],
       ["It is programmed over UPDI (pin 10) with a UPDI programmer such as an Arduino running jtag2updi or a SerialUPDI adapter, not by the classic six-pin ISP.",
        "PA0 is the UPDI/RESET pin: using it as a normal I/O pin takes away easy reprogramming.",
        "Pin numbers here are the 14-pin SOIC. The 1616 and 1617 have different pin counts (20 and 24).",
        "Use megaTinyCore in the Arduino IDE. The pin names in code are PIN_PA4 and so on."],
       [S("Microchip ATtiny1614/1616/1617 datasheet DS40002204A (PDF)", MCH + "ATtiny1614-16-17-DataSheet-DS40002204A.pdf", "pinout figure (14-pin SOIC, page 14, rendered), introduction (memory), electrical speed grades")],
       "Not built here (needs megaTinyCore)", "attiny1614_note",
       note_sketch("ATtiny1614", "ATtiny1614: program it over UPDI with megaTinyCore; the Uno core cannot build for it."),
       "An AVR CPU with event system, ADC, timers and a UPDI interface.", interfaces=("UART", "I2C", "SPI", "ADC", "PWM"), logic_v=5.0,
       note="Pin numbers from the 14-pin SOIC figure of the datasheet (rendered).")

    p = [vcc(1, 1.8, "VDD", "VDD", "Supply, 1.8 V to 5.5 V (datasheet). Put 100 nF at the pin."),
         io(2, "PA6", "PA6", "AIN6, DAC out"), io(3, "PA7", "PA7", "AIN7"), io(4, "PA1", "PA1", "AIN1, MOSI, SDA"), io(5, "PA2", "PA2", "AIN2, MISO, SCL"),
         P(6, "PA0", "PA0 / RESET / UPDI", "ctl", "UPDI programming and debug pin, also reset when the fuse is set."),
         io(7, "PA3", "PA3 / EXTCLK", "AIN3, SCK, external clock input"), gnd(8)]
    ic("attiny412", "ATtiny412 (SOIC-8)", "SOIC-8", p, "ATTINY412", "Microchip",
       "A tinyAVR 1-series chip in 8 pins: 4 KB of flash, six I/O lines and UPDI programming. It is the modern replacement for the ATtiny85 on small jobs.",
       [["Flash / SRAM", "4 KB / 256 bytes (datasheet introduction lists 2/4 KB and 128/256 bytes for the 212/412 pair)"], ["Supply", "1.8 V to 5.5 V (datasheet)"],
        ["Clock", "up to 20 MHz (datasheet introduction)"], ["Programming", "UPDI single pin (datasheet)"]],
       ["Pin 6 is UPDI (and RESET): you program the chip over that one wire, not over the six-pin ISP header.",
        "Only six pins are usable as I/O and PA0 is shared with UPDI, so you have five free pins in practice.",
        "The datasheet covers the 212, 214, 412, 414 and 416: this model is the 8-pin 412 (4 KB). The 212 has half the flash.",
        "Use megaTinyCore in the Arduino IDE."],
       [S("Microchip ATtiny212/214/412/414/416 datasheet DS40002287A (PDF)", MCH + "ATtiny212-214-412-414-416-DataSheet-DS40002287A.pdf", "pinout figure (8-pin SOIC, page 14, rendered), introduction (memory)")],
       "Not built here (needs megaTinyCore)", "attiny412_note",
       note_sketch("ATtiny412", "ATtiny412: program it over UPDI with megaTinyCore; the Uno core cannot build for it."),
       "An AVR CPU with ADC, timers and a UPDI interface.", interfaces=("I2C", "SPI", "ADC", "PWM"), logic_v=5.0,
       note="Pin numbers from the 8-pin SOIC figure of the datasheet (rendered).")


def patch_fqbn(cid, fqbn):
    from batch_digital_3 import patch
    patch(cid, lambda d: d["code"].__setitem__("fqbn", fqbn))


if __name__ == "__main__":
    run()
