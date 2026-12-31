"""Batch: SparkFun Qwiic boards, part 7 (sparkfun4 group, second run, round 15): quad relay, dual and quad solid state relay
(control pins only), MP3 trigger, XM125 radar, and four Qwiic Mini sensors (TMAG5273, STHS34PF80, TMF8820, TMF8821).

    python batch_sparkfun_14.py <folder with <product id>.brd files>

Same method as batch_sparkfun_7.py. Pad names that are not clear on the silkscreen come from the net names in SparkFun's own Eagle
schematic (.sch) at the same commit as the .brd, and are written with '='. The mains-side terminals of the solid state relay boards
are deliberately not modelled as pins.
"""
from batch_sparkfun_7 import bd, gh, EG, LEARN, CDN, RAWGH, Q33  # noqa: F401

EG.update({
    16566: ("Qwiic_Quad_Relay", "ccca82550404b2fb089228c52bb5467fae676fd2", "Hardware/Qwiic_Quad_Relay.brd"),
    15165: ("Qwiic_MP3_Trigger", "73fe2a4df20b4f077626714a39c7b6fee563fd8a", "Hardware/Qwiic MP3 Trigger.brd"),
    24540: ("SparkFun_Qwiic_Pulsed_Radar_Sensor_XM125", "a049212e3c587162418e354e34a03f33e962be72", "Hardware/XM125_Breakout.brd"),
    16810: ("Qwiic_Dual_Solid_State_Relay", "f9fa87f14ecabf325691b4dac59270415eae224c", "Hardware/Qwiic Solid State Relay.brd"),
    16833: ("Qwiic_Quad_Solid_State_Relay", "539c8268b0c5813d5f32cc3e4a8f4f7e78355bd0", "Hardware/Qwiic Solid State Relay.brd"),
    23881: ("SparkFun_Qwiic_Hall_Effect_Sensor_TMAG5273", "d07050cddc7b813a3a273d384f90ada5aa5a642f", "Hardware/Mini/Qwiic_Hall_Effect_Sensor_TMAG5273_Mini.brd"),
    23253: ("SparkFun_Qwiic_Human_Presence_Sensor-STHS34PF80", "44ec023fd380eabd9e093a2e3a7bcab193ad5a97", "Hardware/Mini/SparkFun Qwiic Mini Human Presence Sensor - STHS34PF80.brd"),
    19218: ("SparkFun_Qwiic_dToF_Imager-TMF882X", "740270a20d78007335bffadc37cc784e1ea64e54", "Hardware/TMF8820_Mini/SparkFun_dToF-TMF8820_Mini.brd"),
    19451: ("SparkFun_Qwiic_dToF_Imager-TMF882X", "740270a20d78007335bffadc37cc784e1ea64e54", "Hardware/TMF8821_Mini/SparkFun_dToF-TMF8821_Mini.brd"),
})

I2C_PU = "The I2C lines have pull-up resistors on the board (a jumper on the back); cut it if several boards share one bus (guide)."
SSR_WARN = ("This board switches mains AC. The model here shows only the low-voltage control pins; the AC screw terminals and the relays are drawn as plain parts. "
            "Only people who know how to work safely with mains should wire it, and it should be in an enclosure (product page).")


def hw(pid):
    return RAWGH + EG[pid][0] + "/" + EG[pid][1] + "/docs/hardware_overview.md"


def run():
    # ------------------------------------------------------------ 1. Quad relay
    t = lambda n: [f"=NO{n}@NO{n}", f"=COM{n}@COM{n}", f"=NC{n}@NC{n}"]
    pt = {"3V3": ("power", "3.3 V supply for the ATtiny84A and the I2C side. The guide says a Qwiic connector or this pin powers it; the relays are powered separately through the barrel jack.", {"accepts": [3.0, 3.6]}),
          "VIN": ("power", "Barrel jack centre pin (schematic net VIN). The guide gives 7 V to 12 V for v2.0; it feeds the 5 V relay supply through a regulator. Close the 5V wall adapter jumper to feed 5 V directly.", {"accepts": [7.0, 12.0]}),
          "GND JACK": ("gnd", "Barrel jack ground (schematic net GND)."), "GND BREAK": ("gnd", "Barrel jack ground break pad (schematic net GND).")}
    for n in "1234":
        pt[f"NO{n}"] = ("lead", f"Relay {n} normally open contact: connected to COM{n} only while the relay is on.")
        pt[f"COM{n}"] = ("lead", f"Relay {n} common contact (the middle terminal).")
        pt[f"NC{n}"] = ("lead", f"Relay {n} normally closed contact: connected to COM{n} while the relay is off.")
    bd(16566, "sparkfun-quad-relay-qwiic", "Qwiic Quad Relay (SparkFun)", "ATTINY84",
       "Four relays you switch over I2C, each with its own screw terminal and LED, for lamps, fans and other loads. An ATtiny84A on the board takes the I2C commands.",
       [["Relays", "four JZC-11F relays, 5 A at 250 VAC or 30 VDC each (product page)"], ["Barrel jack", "7 V to 12 V for v2.0 (guide); close a jumper for a 5 V adapter"],
        ["Logic supply", "3.3 V through Qwiic or the 3V3 pin (guide)"], ["I2C address", "0x6D default, 0x6C by jumper, software configurable (product page)"],
        ["Current", "about 250 mA with all four relays on (guide)"], ["Terminals", "26 to 14 AWG wire (product page)"]],
       ["The terminals can switch mains. Do that only if you know how, with the power off while wiring, and keep the board in an enclosure. For learning, switch a low-voltage load (a 12 V lamp or fan) on a separate supply.",
        "There are two power systems: 3.3 V for the ATtiny84A and I2C (Qwiic or the 3V3 pin) and a 5 V system for the relays (barrel jack). The Qwiic cable alone will not switch a relay (guide).",
        "The barrel jack takes 7 V to 12 V for v2.0 and the regulator gets warm with higher voltage (guide). Close the 5V wall adapter jumper if you use a 5 V adapter, so the regulator is skipped.",
        "This is v2.0 of the board (COM-16566). Version 1.0 had a linear regulator and a slightly different relay circuit (guide)."],
       [("J1", ["=SCL@SCL", "=SDA@SDA", "=3V3@3V3", "=GND@GND"]), ("J5", t(1)), ("J6", t(2)), ("J7", t(3)), ("J8", t(4)),
        ("J4", ["=GND JACK@GND_JACK", "=GND BREAK@GND_BRK", "=VIN@VIN"])],
       pt,
       guide=LEARN + "qwiic-quad-relay-hookup-guide", accepts=(3.0, 3.6), category="output",
       datasheet=None,
       extra_sources=[("SparkFun Qwiic Quad Relay Eagle schematic", gh(16566, "Hardware/Qwiic_Quad_Relay.sch"), "net names of the header and screw terminals (SCL, SDA, 3.3V, GND, NO1..NO4, COM1..COM4, NC1..NC4, VIN)")],
       expect="Expect 0x6D (0x6C if the address jumper was changed).",
       chip_text="The ATtiny84A microcontroller that takes I2C commands and switches the relays through opto-isolators (guide).",
       guide_used_for="power systems, relays, jumpers and safety notes (the hookup guide's hardware overview)",
       note="The relays and the barrel jack are drawn as boxes. The SPI test points J9 are not pins.")

    # ------------------------------------------------------------ 2/3. Dual and quad solid state relay (control pins only)
    for pid, cid, nm, addr, cnt, chip_spec, extra in (
            (16810, "sparkfun-dual-ssr-qwiic", "Qwiic Dual Solid State Relay (SparkFun)", "0x0A default, 0x0B by jumper (product page)", "two",
             [["Load voltage", "12 V to 280 VAC (product page)"], ["Current", "25 A through the relay with forced air cooling; 10 A recommended without it (product page)"]],
             "Each relay is rated 25 A with forced air cooling and 10 A without (product page)."),
            (16833, "sparkfun-quad-ssr-qwiic", "Qwiic Quad Solid State Relay Kit (SparkFun)", "0x08 default, 0x09 by jumper (product page)", "four",
             [["Current", "40 A per relay (product page)"], ["Relays", "four 40 A solid state relays, 3 V to 32 V DC input (product page)"]],
             "This is a retired kit (product page); the guide and files are still online. For small loads of 4 A to 10 A air cooling is enough, and above that the page recommends a heat sink.")):
        bd(pid, cid, nm, "ATTINY84",
           f"Switches {cnt} AC loads from a microcontroller over I2C, using solid state relays that turn on at the zero crossing of the mains wave. An ATtiny84 on the board takes the I2C commands.",
           chip_spec + [["Logic supply", "2.5 V to 3.6 V, 3.3 V recommended (product page)"], ["I2C address", addr]],
           [SSR_WARN,
            "The control side runs from 3.3 V (2.5 V to 3.6 V, product page): use 3V3 or Qwiic, never 5 V. Switching many relays on a 3.3 V bus can cause voltage spikes, so use a separate supply for big setups (product page).",
            extra,
            "The relays are zero-cross, normally open types, so they only switch on at a zero crossing and cannot dim a load (product page)."],
           [("J1", ["=SCL@SCL", "=SDA@SDA", "=3V3@3V3", "=GND@GND"]), ("J6" if pid == 16810 else "J4", ["=RST@RST"])],
           {"3V3": ("power", "3.3 V supply in; the product page gives 2.5 V to 3.6 V and recommends 3.3 V.", {"accepts": [2.5, 3.6]}),
            "RST": ("sig_in", "Reset input of the ATtiny84 (schematic net !RESET). Leave it alone for normal use.")},
           guide=LEARN + ("sparkfun-qwiic-dual-solid-state-relay-hookup-guide" if pid == 16810 else "sparkfun-qwiic-quad-solid-state-relay-kit-hookup-guide"), accepts=(2.5, 3.6),
           category="output",
           extra_sources=[("SparkFun Qwiic Solid State Relay Eagle schematic", gh(pid, "Hardware/Qwiic Solid State Relay.sch"), "net names of the control header (SCL, SDA, 3.3V, GND, !RESET)"),
                          ("SparkFun Qwiic %s Solid State Relay schematic (PDF)" % ("Dual" if pid == 16810 else "Quad"),
                           CDN + ("6/8/4/0/a/Qwiic_Dual_Solid_State_Relay_Schematic.pdf" if pid == 16810 else "learn_tutorials/1/1/8/6/SparkFun_Qwiic_Quad_Solid_State_Relay-Schematic.pdf"), "board circuit")],
           expect="Expect " + ("0x0A" if pid == 16810 else "0x08") + " (the other address if the address jumper was changed).",
           chip_text="The ATtiny84 microcontroller that takes I2C commands and drives the solid state relays (product page).",
           note="Only the low-voltage control header and reset pad are modelled; the AC terminals, the relays and the test points are drawn as plain parts or left out.")

    # ------------------------------------------------------------ 4. MP3 trigger
    bd(15165, "sparkfun-mp3-trigger-qwiic", "Qwiic MP3 Trigger (SparkFun)", "WT2003",
       "Plays MP3 files from a microSD card on command over I2C, or when you pull one of its four trigger pins low, with a headphone jack and a small speaker amplifier on the board.",
       [["Supply", "3.3 V; must not be above 3.6 V (guide)"], ["Standby current", "40 mA, and 40 mA playing over headphones (product page)"],
        ["Speaker current", "150 mA to 300 mA into an 8 ohm speaker at full volume (product page)"], ["Amplifier", "class D mono, up to 1.4 W (guide)"],
        ["I2C address", "0x37 default, 0x36 with the ADR jumper closed (guide)"], ["Tracks", "up to 255 tracks (product page)"], ["Volume", "32 levels (product page)"]],
       ["It is a 3.3 V board and must not be powered above 3.6 V, the microSD limit (guide). The I/O pins are 5 V tolerant (guide).",
        "The current is higher than the product page says: the guide gives about 35 mA standby and over 400 mA with an 8 ohm speaker at full volume, so make sure your 3.3 V source can deliver it (or power the board from its USB-C port).",
        "The guide says SparkFun found the datasheet's left and right audio outputs swapped, so the L and R of the breakout pins and the headphone jack are reversed from the chip's labels.",
        "While the USB-C cable is connected to a computer, playing is disabled and the card shows up as a drive (guide)."],
       [("J3", ["GND", "3.3V@3V3", "SDA", "SCL"]), ("J5", ["INT"]), ("J10", ["RST"]),
        ("J12", ["=T4@T4", "=T3@T3", "=T2@T2", "=T1@T1"]), ("JP10", ["=GND AUD@GND_AUD", "=R@AUD_R", "=L@AUD_L"]), ("JP12", ["=OUT+@OUT_P", "=OUT-@OUT_N"])],
       {"3V3": ("power", "3.3 V supply in; the guide says it must not exceed 3.6 V.", {"accepts": [3.0, 3.6]}),
        "INT": ("sig_out", "Interrupt output, open drain (guide): it has a 10 kOhm pull-up connected by the INT jumper.", {"drives_v": 0}),
        "RST": ("sig_in", "Reset input (schematic net !RST)."),
        "T4": ("sig_in", "Trigger 4 (schematic net TRIGGER4): pulling a trigger pin low plays the matching file, for example pin 3 plays T003.mp3 and pins 1 and 4 together play T005.mp3 (product page)."),
        "T3": ("sig_in", "Trigger 3 (schematic net TRIGGER3)."), "T2": ("sig_in", "Trigger 2 (schematic net TRIGGER2)."), "T1": ("sig_in", "Trigger 1 (schematic net TRIGGER1)."),
        "GND AUD": ("gnd", "Ground of the audio output header (schematic net GND)."),
        "R": ("analog", "Audio output, schematic net AC-R. The guide says the left and right channels are swapped on the breakout pins and the jack."),
        "L": ("analog", "Audio output, schematic net AC-L. See the note about swapped channels."),
        "OUT+": ("lead", "Speaker output +, to the mono class D amplifier output (schematic net OUT+); the speaker poke-home connector sits beside it."),
        "OUT-": ("lead", "Speaker output - (schematic net OUT-). Do not connect it to ground: the class D output is a bridge.")},
       guide=LEARN + "qwiic-mp3-trigger-hookup-guide", accepts=(3.0, 3.6), category="module", interfaces=("I2C", "Trigger pins"),
       datasheet=("WT2003S-16S MP3 decoder datasheet (SparkFun copy)", CDN + "7/c/0/c/6/WT2003S-16S_Chip_V1.03.pdf", "the decoder chip"),
       extra_sources=[("SparkFun Qwiic MP3 Trigger Eagle schematic", gh(15165, "Hardware/Qwiic MP3 Trigger.sch"), "net names of the trigger, audio and speaker pads"),
                      ("SparkFun Qwiic MP3 Trigger schematic (PDF)", CDN + "f/5/4/0/7/SparkFun_Qwiic_MP3_trigger_V2_schematic.pdf", "board circuit")],
       expect="Expect 0x37.",
       chip_text="The WT2003S MP3 decoder IC: it plays MP3 files from the microSD card and shows the card as a USB drive (guide).",
       note="The J11 row of ground pads, the ISP header and the two solder jumper rows are not modelled as pins. The USB-C connector, jack and speaker connector are boxes.")

    # ------------------------------------------------------------ 5. XM125
    bd(24540, "sparkfun-xm125-radar-qwiic", "XM125 pulsed coherent radar (SparkFun Qwiic)", "XM125",
       "A 60 GHz pulsed coherent radar sensor (Acconeer A121) with its own microcontroller, reading distance, presence and motion out to metres, over I2C and a USB-C serial port.",
       [["Radar", "60 GHz pulsed coherent radar, A121 (guide)"], ["Range", "up to 20 m, depending on object and lens (guide)"], ["Supply", "5 V or 3.3 V, all logic 3.3 V (product page)"],
        ["Microcontroller", "STM32L431, Cortex-M4, 80 MHz, 128 kB flash, 68 kB RAM (guide)"], ["I2C address", "0x52 default (product page)"], ["Board", "25.4 mm x 50.8 mm (guide)"]],
       ["All the I/O pins are 3.3 V. The power can come from USB-C or the VU pin at 5 V (not above 6 V), or 3.3 V on the 3V3 pins (guide).",
        "Radar at this frequency is regulated in some countries; check local rules before use (guide).",
        "The I2C address select pin and jumper are not working yet in the current firmware (guide); the address is 0x52.",
        "GPIO1 and GPIO2/BOOT are not functional with the current firmware (guide). The BOOT pin and button connect to 3.3 V and put the module in the bootloader when it starts."],
       [("J14", ["=RST@RST", "=SWDCLK@SWDCLK", "=SWDIO@SWDIO", "=GND@GND", "=GND 2@GND_2", "=VU@VU", "=1V8@V1V8", "=3V3 B@V3V3_B", "=INT@INT"]),
        ("J15", ["=WU@WU", "=SCL@SCL", "=SDA@SDA", "=3V3@3V3", "=GND 3@GND_3", "=ADDR@ADDR", "=RX@RX", "=TX@TX", "=IO0@IO0", "=IO1@IO1", "=BOOT@BOOT"])],
       {"RST": ("sig_in", "Reset: the reset button connects this to ground and resets the XM125 (guide); the net is !XM125_RESET."),
        "SWDCLK": ("io", "Serial wire debug clock (guide)."), "SWDIO": ("io", "Serial wire debug data (guide)."),
        "GND 2": ("gnd", "Second ground pin of the header (schematic net GND)."), "GND 3": ("gnd", "Ground (schematic net GND)."),
        "VU": ("power", "USB 5 V rail (V_USB): feeds the 3.3 V regulator; the guide says it must not exceed 6 V.", {"accepts": [4.5, 6.0]}),
        "1V8": ("power", "1.8 V output of the on-board RT9080 regulator (schematic net 1.8V). It is an output; do not feed it.", {"volts": 1.8}),
        "3V3 B": ("power", "3.3 V rail on the second header (schematic net 3.3V): output of the AP2112K regulator. You can feed a clean 3.3 V here instead of using USB (guide).", {"accepts": [3.0, 3.6]}),
        "INT": ("sig_out", "Interrupt output of the XM125 to your microcontroller (guide)."),
        "WU": ("sig_in", "Wake up (WAKE_UP): sets the module into low power mode. It is tied to 3.3 V by the closed WU jumper; cut the jumper to drive it yourself (guide)."),
        "3V3": ("power", "3.3 V supply in; a clean 3.3 V can power the board here, as the guide says for the Qwiic or PTH 3.3 V pins.", {"accepts": [3.0, 3.6]}),
        "ADDR": ("sig_in", "I2C address select (XM125_I2C_ADDRESS); not functional yet in the current firmware (guide)."),
        "RX": ("sig_in", "Debug UART receive (DEBUG_RX, guide)."),
        "TX": ("sig_out", "Debug UART transmit (DEBUG_TX, guide).", {"drives_v": 3.3}),
        "IO0": ("io", "General purpose I/O GPIO0, functional only with the presence detector firmware (guide)."),
        "IO1": ("io", "General purpose I/O GPIO1, not functional in the current firmware (guide)."),
        "BOOT": ("io", "GPIO2/BOOT0: the boot button connects it to 3.3 V to enter the bootloader at start; its GPIO function is not functional yet (guide).")},
       guide=hw(24540), accepts=(3.0, 3.6),
       datasheet=("Acconeer XM125 module datasheet (SparkFun docs copy)", "https://docs.sparkfun.com/SparkFun_Qwiic_Pulsed_Radar_Sensor_XM125/assets/component_documentation/XM125_datasheet-3133248.pdf", "the XM125 module"),
       extra_sources=[("SparkFun XM125 Eagle schematic", gh(24540, "Hardware/XM125_Breakout.sch"), "net names of the two headers"),
                      ("SparkFun XM125 schematic (PDF)", "https://docs.sparkfun.com/SparkFun_Qwiic_Pulsed_Radar_Sensor_XM125/assets/board_files/SparkFun_Qwiic_Pulsed_Coherent_Radar_Sensor_Breakout-XM125_Schematic_v10.pdf", "board circuit")],
       expect="Expect 0x52.", interfaces=("I2C", "USB serial"),
       wiring=[dict(pin="3V3", to="arduino-uno-r3:3V3"), dict(pin="GND", to="arduino-uno-r3:GND_1"), dict(pin="SDA", to="arduino-uno-r3:SDA"), dict(pin="SCL", to="arduino-uno-r3:SCL")],
       chip_text="The Acconeer XM125 module: the A121 60 GHz radar with an STM32L431 microcontroller (guide).",
       guide_used_for="power, UARTs, I2C, buttons, SWD pins, extra pins and jumpers (the repository's hardware overview page)",
       note="The USB-C connector, the two buttons and the 2x5 SWD footprint are drawn as simple boxes or left out.")

    # ------------------------------------------------------------ 6. TMAG5273 mini
    bd(23881, "sparkfun-tmag5273-mini-qwiic", "TMAG5273 3D Hall-effect sensor Mini (SparkFun Qwiic)", "TMAG5273",
       "The same three-axis Hall-effect sensor as the standard Qwiic TMAG5273 board, on a half-size 0.5 by 1 inch board with two Qwiic connectors and six pins.",
       [["Magnetic range", "+/-40 mT or +/-80 mT (product page)"], ["Voltage range", "1.7 V to 3.6 V (product page)"], ["Current", "2.3 mA active, 1 uA wake-up and sleep, 5 nA sleep (product page)"],
        ["Rotational accuracy", "+/-0.5 degrees per 360 degrees (product page)"], ["I2C address", "0x35 default (product page)"], ["Operating temperature", "-40 to 125 C (product page)"]],
       ["The guide says the sensor may not respond below 2.3 V, so use 2.3 V to 3.6 V, not 1.7 V (guide).",
        "The sensor has no software reset. The DISABLE pin power-cycles just this sensor without cutting the Qwiic supply (guide). The Mini has no disable button.",
        "The red PWR LED can glow dimly at a voltage too low for the sensor to run (guide), so a lit LED does not prove it works.",
        "This is the Mini board (SEN-23881). The standard 1 inch board is a separate part on this site."],
       [("J3", ["=GND@GND", "=3V3@3V3", "=SDA@SDA", "=SCL@SCL", "=DISABLE@DISABLE", "=INT@INT"])],
       {"3V3": ("power", "3.3 V supply in (schematic net 3.3V). The sensor's range is 1.7 V to 3.6 V; the guide recommends 2.3 V to 3.6 V.", {"accepts": [1.7, 3.6]}),
        "DISABLE": ("sig_in", "Resets the TMAG5273 by switching its power without interrupting the Qwiic supply (guide). Leave it alone for normal use."),
        "INT": ("sig_out", "Interrupt output (schematic net !INT): configurable to trigger on a wake-up or threshold setting, or on a new measurement (guide).")},
       guide=hw(23881), accepts=(1.7, 3.6),
       datasheet=("TI TMAG5273 datasheet (SparkFun copy)", "https://docs.sparkfun.com/SparkFun_Qwiic_Hall_Effect_Sensor_TMAG5273/assets/component_documentation/tmag5273.pdf", "the chip itself"),
       extra_sources=[("SparkFun TMAG5273 Mini Eagle schematic", gh(23881, "Hardware/Mini/Qwiic_Hall_Effect_Sensor_TMAG5273_Mini.sch"), "net names of the six pins"),
                      ("SparkFun TMAG5273 Mini schematic (PDF)", "https://docs.sparkfun.com/SparkFun_Qwiic_Hall_Effect_Sensor_TMAG5273/assets/board_files/schematic-mini.pdf", "board circuit")],
       expect="Expect 0x35.",
       chip_text="The TMAG5273 from Texas Instruments: a low-power 3D Hall-effect sensor with an angle calculation engine (guide).",
       guide_used_for="TMAG5273 features, power, DISABLE pin and jumpers (the guide's hardware overview page)",
       note="The pad names come from the net names in the Eagle schematic, because the silkscreen labels in the Eagle file are not placed beside their pads.")

    # ------------------------------------------------------------ 7. STHS34PF80 mini
    bd(23253, "sparkfun-sths34pf80-mini-qwiic", "STHS34PF80 presence and motion sensor Mini (SparkFun Qwiic)", "STHS34PF80",
       "The ST infrared presence and motion sensor on a half-size 1 by 0.5 inch board with two Qwiic connectors and six pins.",
       [["Voltage range", "1.7 V to 3.6 V (product page)"], ["Current draw", "10 uA (product page)"], ["Optical wavelength", "5 to 20 um (product page)"],
        ["Range", "4 m for objects 70 x 25 cm (product page)"], ["Field of view", "80 degrees (product page)"], ["Output data rate", "0.25 to 30 Hz (product page)"],
        ["I2C address", "0x5A default (product page)"]],
       ["It is a 3.3 V part (1.7 V to 3.6 V). The Qwiic system runs on 3.3 V (guide).",
        "To use SPI instead of I2C, CS must be pulled low at power-up (guide); left alone, the chip stays on I2C.",
        "It senses heat, not a picture: it tells you that something warm is present or moving, not what it is.",
        "This is the Mini board (SEN-23253). The standard 1 inch board is a separate part on this site."],
       [("J3", ["=GND@GND", "=3V3@3V3", "=SDA@SDA", "=SCL@SCL", "=CS@CS", "=INT@INT"])],
       {"3V3": ("power", "3.3 V supply in (schematic net 3.3V). The chip's range is 1.7 V to 3.6 V (guide).", {"accepts": [1.7, 3.6]}),
        "CS": ("sig_in", "SPI chip select (schematic net !CS). The guide says CS must be low at boot to enable SPI; leave it alone for I2C."),
        "INT": ("sig_out", "Interrupt output (schematic net INT): signals that data is available, or a detection (guide).")},
       guide=hw(23253), accepts=(1.7, 3.6), interfaces=("I2C", "SPI"),
       datasheet=("ST STHS34PF80 datasheet (SparkFun copy)", "https://docs.sparkfun.com/SparkFun_Qwiic_Human_Presence_Sensor-STHS34PF80/assets/component_documentation/sths34pf80.pdf", "the chip itself"),
       extra_sources=[("SparkFun STHS34PF80 Mini Eagle schematic", gh(23253, "Hardware/Mini/SparkFun Qwiic Mini Human Presence Sensor - STHS34PF80.sch"), "net names of the six pins"),
                      ("SparkFun STHS34PF80 Mini schematic (PDF)", "https://docs.sparkfun.com/SparkFun_Qwiic_Human_Presence_Sensor-STHS34PF80/assets/board_files/schematic-mini.pdf", "board circuit")],
       expect="Expect 0x5A.",
       chip_text="The STHS34PF80 from STMicroelectronics: an infrared presence and motion sensor (a thermopile) with built-in detection (product page).",
       guide_used_for="STHS34PF80 power, I2C and SPI pins, interrupt pin (the guide's hardware overview page)",
       note="The pad names come from the net names in the Eagle schematic, because the silkscreen labels in the Eagle file are not placed beside their pads.")

    # ------------------------------------------------------------ 8/9. TMF8820 mini and TMF8821 mini
    for pid, cid, chip, zones, gz in ((19218, "sparkfun-tmf8820-mini-qwiic", "TMF8820", "3x3", "The TMF8820 is limited to 3x3 zones (guide)."),
                                      (19451, "sparkfun-tmf8821-mini-qwiic", "TMF8821", "4x4", "The TMF8821 supports 3x3, 4x4 and 3x6 zones (guide); this board's product page lists 4x4.")):
        bd(pid, cid, f"{chip} dToF imager Mini (SparkFun Qwiic)", "TMF882",
           f"A direct time-of-flight multizone distance sensor from ams OSRAM on a half-size 0.5 inch board: it reads {zones} zones at once, from 10 mm to 5 m, over I2C.",
           [["Zones", f"{zones} configurable multi-zone (product page)"], ["Range", "10 mm to 5000 mm at 30 Hz (product page)"], ["Light source", "Class 1 940 nm VCSEL (product page)"],
            ["Operating voltage", "2.7 V to 3.6 V, typically 3.3 V via Qwiic (product page)"], ["Current", "8 uA standby, 57 mA active (product page)"],
            ["I2C address", "0x41 (product page)"]],
           ["It is a 3.3 V board (2.7 V to 3.6 V on the product page). Do not give it 5 V.",
            "It draws 57 mA while measuring and 8 uA in standby (product page), which matters on a battery.",
            "INT is an open-drain output on the chip (datasheet): it needs a pull-up if your input does not have one.",
            gz],
           [("J6", ["=GND@GND", "=3V3@3V3", "=SDA@SDA", "=SCL@SCL"]), ("J2", ["=GP0@GP0", "=INT@INT"]), ("J3", ["=EN@EN", "=GP1@GP1"])],
           {"3V3": ("power", "3.3 V supply in. The product page gives 2.7 V to 3.6 V.", {"accepts": [2.7, 3.6]}),
            "GP0": ("io", "General purpose pin GPIO0 of the chip, also the SYNC input (schematic net GPIO0/SYNC)."),
            "INT": ("sig_out", "Interrupt output (schematic net !INT). The datasheet calls it an open-drain output.", {"drives_v": 0}),
            "EN": ("sig_in", "Enable pin (the chip's EN). The product page lists it as a pin for direct hardware control."),
            "GP1": ("io", "General purpose pin GPIO1 of the chip.")},
           guide=LEARN + "2289", accepts=(2.7, 3.6),
           datasheet=("ams OSRAM TMF8820/21/28 datasheet (SparkFun repo copy)", gh(pid, "Documents/TMF882X_DataSheet.pdf"), "pin list (EN, GPIO0, GPIO1, INT open drain, SDA, SCL)"),
           extra_sources=[(f"SparkFun dToF {chip} Mini Eagle schematic", gh(pid, EG[pid][2][:-4] + ".sch"), "net names of the pads"),
                          (f"SparkFun dToF {chip} Mini schematic (PDF)", CDN + ("0/d/4/3/e/SparkFun_dToF-TMF8820_Mini_Schematic.pdf" if pid == 19218 else "d/5/9/e/a/SparkFun_dToF-TMF8821_Mini_Schematic.pdf"), "board circuit")],
           expect="Expect 0x41.",
           chip_text=f"The {chip} from ams OSRAM: a direct time-of-flight sensor with an integrated 940 nm VCSEL emitter (product page).",
           guide_used_for="TMF8820 and TMF8821 characteristics, I2C address and operation (the hookup guide)",
           note="The pad names come from the net names in the Eagle schematic.")


if __name__ == "__main__":
    run()
