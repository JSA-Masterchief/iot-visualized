"""Batch: SparkFun Qwiic boards, part 5 (sparkfun4 group, round 15): BNO086 IMU, CO2 sensor, GPIO expander, power switch,
gas sensor, crypto chip, alphanumeric display.

    python batch_sparkfun_11.py <folder with <product id>.brd files>

Same method as batch_sparkfun_7.py. Where the silkscreen text is garbled or shared (GPIO latch terminals, power switch output
side, ZMOD4450, alphanumeric display), the pad names come from the net names in SparkFun's own Eagle schematic (.sch) at the same
commit as the .brd, and are written with '=' so the reader does not try to match them against silkscreen text.
"""
from batch_sparkfun_7 import bd, gh, EG, LEARN, CDN, RAWGH, Q33  # noqa: F401

EG.update({
    22857: ("SparkFun_VR_IMU_Breakout_BNO086_QWIIC", "fc8ed693a5193c8faec3098f29d206dea171958e", "Hardware/SparkFun_VR_IMU_Breakout_BNO086_QWIIC.brd"),
    22956: ("SparkFun_Qwiic_CO2_Sensor_XENSIV_PAS", "08a65f08c40e3a63d90a3495de2a7a21fed05588", "Hardware/SparkFun_Qwiic_CO2_Sensor_XENSIV_PAS.brd"),
    16677: ("SparkFun_Refrigeration_Gas_Sensor_ZMOD4450_Qwiic", "265d15c7acec81ca38a64c36feb75c299d38801f", "Hardware/SparkFun Refrigerator Gas Sensor - ZMOD4450.brd"),
    15838: ("SparkFun_Cryptographic_Co-Processor_Breakout_ATECC608A_Qwiic", "a9a339c4b7ac3794252c8a24e5d9b2c1dacdae88", "Hardware/SparkFun_Cryptographic_Co-processor_ATECC608A.brd"),
    17047: ("Qwiic_GPIO", "d3fc4672ccd731266f01de194a290f7923f77d8a", "Hardware/Qwiic_GPIO.brd"),
    16740: ("SparkFun_Qwiic_Power_Switch", "53923a22dddca15f32a1b240cad53cb96e67f99f", "Hardware/Qwiic Power Switch.brd"),
    16916: ("Qwiic_Alphanumeric_Display_Breakout", "93e6d110892d22604cbe8f278291b2ed05fefd52", "Hardware/Qwiic_Alphanumeric_Display.brd"),
})


def hw(pid, name="hardware_overview"):
    return RAWGH + EG[pid][0] + "/" + EG[pid][1] + "/docs/" + name + ".md"


def sch(pid, fname):
    return gh(pid, "Hardware/" + fname)


def run():
    # ------------------------------------------------------------ 1. BNO086
    bd(22857, "sparkfun-bno086-qwiic", "BNO086 VR IMU (SparkFun Qwiic)", "BNO08",
       "A nine-axis motion sensor with a built-in processor that fuses its accelerometer, gyroscope and magnetometer into a ready orientation (rotation vector), for VR, robots and drones.",
       [["Operating voltage", "2.4 V to 3.6 V, VDDIO and VDD tied together on the board (guide)"], ["Interfaces", "I2C up to 400 kHz (default), SPI up to 3 MHz, UART 3 Mbps (product page)"],
        ["Rotation vector", "dynamic error 3.5 degrees, static error 2.0 degrees (product page)"], ["Gyroscope accuracy", "3.1 degrees per second (product page)"],
        ["Magnetometer accuracy", "1.4 uT (product page)"], ["I2C address", "0x4B default, 0x4A alternate (product page)"]],
       ["It is a 3.3 V board (2.4 V to 3.6 V). Do not give it 5 V.",
        "The guide warns the I2C timing is finicky: the library does not support two BNO086 on one bus, and a Qwiic Mux between the microcontroller and the BNO086 is not recommended (guide).",
        "Protocol selection (I2C, SPI, UART) is set by the PS0 and PS1 jumpers on the back, and the board ships set to I2C (guide). SPI and UART need jumper changes first.",
        "The guide's jumper section still shows an older address text. The product page and the guide's I2C section give 0x4B as the default and 0x4A as the alternative."],
       [("J3", ["GND", "3V3", "SDA", "SCL"]), ("J7", ["RST", "INT"]),
        ("J6", ["GND", "3V3", "SCK", "SO", "SI", "CS", "WAK", "RST"])],
       {"3V3": ("power", "3.3 V supply in. The guide gives the operating voltage as 2.4 V to 3.6 V and says 3V3 is on both edges of the board.", {"accepts": [2.4, 3.6]}),
        "RST": ("sig_in", "Reset input, active low: pull it low to reset the chip (guide). It is on both sides of the board."),
        "INT": ("sig_out", "Interrupt output, active low: the chip pulls it low when it is ready to communicate (guide).", {"drives_v": 3.3}),
        "SCK": ("sig_in", "SPI clock input. The guide says it is also tied to the I2C clock (SCL) and the UART RXI pin."),
        "SO": ("sig_out", "SPI data out of the chip (POCI). The guide says it is also tied to the I2C data (SDA) and the UART TXO pin.", {"drives_v": 3.3}),
        "SI": ("sig_in", "SPI data in (PICO). The guide says it is also connected to the address jumper: tie to 3.3 V to change the I2C address."),
        "CS": ("sig_in", "SPI chip select, active low (guide)."),
        "WAK": ("sig_in", "Wake input, active low: pull it low to wake the chip's processor from sleep (guide).")},
       guide=hw(22857), accepts=(2.4, 3.6), interfaces=("I2C", "SPI", "UART"),
       datasheet=("CEVA BNO080/BNO085 datasheet (SparkFun docs copy)", "https://docs.sparkfun.com/SparkFun_VR_IMU_Breakout_BNO086_QWIIC/assets/component_documentation/BNO080_085-Datasheet_v1.16.pdf", "the BNO08x family"),
       extra_sources=[("SparkFun BNO086 schematic (PDF)", "https://docs.sparkfun.com/SparkFun_VR_IMU_Breakout_BNO086_QWIIC/assets/board_files/SparkFun_VR_IMU_Breakout_BNO086_QWIIC_Schematic_v10.pdf", "header pins")],
       expect="Expect 0x4B (0x4A if the address was changed).",
       chip_text="The BNO086 from CEVA: a 9-axis IMU with an on-chip sensor-fusion processor (guide).",
       guide_used_for="BNO086 characteristics, power, I2C, SPI, UART, miscellaneous pins and jumpers (the guide's hardware overview page)",
       note="The UART header (J1), the BOOT and PS0/PS1 pads are not modelled as pins. The 0x4B default comes from the guide and product page.")

    # ------------------------------------------------------------ 2. XENSIV PAS CO2
    bd(22956, "sparkfun-pasco2-qwiic", "XENSIV PAS CO2 sensor (SparkFun Qwiic)", "PASCO2",
       "A photoacoustic CO2 sensor from Infineon that reports CO2 in ppm directly over I2C, UART or PWM. The board makes the 12 V its infrared emitter needs from the 3.3 V Qwiic supply.",
       [["CO2 range", "0 to 32,000 ppm (guide)"], ["CO2 accuracy", "+/-(30 ppm + 3% of reading) between 400 ppm and 5,000 ppm (guide)"], ["Supply", "VDD3.3 3.0 V to 3.6 V, VDD12 10.8 V to 13.2 V (product page)"],
        ["Ambient temperature", "0 to 50 C (guide)"], ["Humidity", "0 to 85 %RH (guide)"], ["Measurement period", "5 s to 4095 s (guide)"], ["I2C address", "0x28 (guide)"]],
       ["It is a 3.3 V board: the 12 V for the infrared emitter is made on the board by an AP3012 boost converter from the 3.3 V Qwiic supply (guide). If you feed 12 V yourself, it must stay between 10.8 V and 13.2 V (guide).",
        "The EN pin is the boost converter's enable. The sensor's INT pin can warn about one second before a measurement, and tying INT to EN turns the 12 V supply on only when needed (guide).",
        "I2C is the default interface. UART needs the PSEL jumper changed and PWM needs the PWM jumper changed, both on the back of the board (guide).",
        "The 12 V supply and the PWM output pads are on the other edge of the board and are not modelled as pins here."],
       [("J4", ["INT", "EN", "SCL", "SDA", "3V3", "GND"]), ("J5", ["RX", "GND", "TX"])],
       {"3V3": ("power", "3.3 V supply in. The product page gives VDD3.3 as 3.0 V to 3.6 V.", {"accepts": [3.0, 3.6]}),
        "INT": ("sig_out", "Interrupt output of the PAS CO2: alarm thresholds, data ready, sensor busy, or an early notice before a measurement (guide)."),
        "EN": ("sig_in", "Enable pin of the on-board AP3012 boost regulator that makes the 12 V for the emitter (guide). It sits next to INT so the two can be tied together."),
        "RX": ("io", "UART pin labelled RX. The UART is off by default; changing the PSEL jumper on the back enables it (guide). The guide does not say which way the label points, so check the schematic before you wire it."),
        "TX": ("io", "UART pin labelled TX. The UART is off by default (PSEL jumper, guide). Check the schematic for the direction before you wire it.")},
       guide=hw(22956), accepts=(3.0, 3.6), interfaces=("I2C", "UART", "PWM"),
       datasheet=("Infineon PASCO2V01 datasheet (SparkFun copy)", CDN + "b/f/4/b/0/Infineon-PASCO2V01-DataSheet-v01_03-DataSheet-v01_03-EN.pdf", "the sensor"),
       extra_sources=[("SparkFun XENSIV PAS CO2 schematic (PDF)", CDN + "3/4/1/3/9/SparkFun_Qwiic_CO2_Sensor_XENSIV_PAS.pdf", "header pins")],
       expect="Expect 0x28.",
       chip_text="The XENSIV PAS CO2 from Infineon: a photoacoustic CO2 sensor with a built-in microcontroller that outputs ppm (guide).",
       guide_used_for="PAS CO2 parameters, power and boost circuit, interfaces, jumpers (the guide's hardware overview page)")

    # ------------------------------------------------------------ 3. Qwiic GPIO (TCA9534)
    gp = lambda t: ("io", t, {"drives_v": "vcc"})
    bd(17047, "sparkfun-gpio-tca9534-qwiic", "GPIO expander TCA9534 (SparkFun Qwiic)", "TCA9534",
       "Adds eight extra digital input/output pins to your microcontroller over I2C, brought out to latch terminals, plus an interrupt pin that tells you when an input changed.",
       [["I/O pins", "eight, each an input at power-on (guide)"], ["I2C address", "0x27 default; three jumpers give up to eight boards on one bus (product page, guide)"],
        ["Chip supply", "1.65 V to 5.5 V; 3.3 V recommended (guide)"], ["I2C speeds", "100 kHz and 400 kHz (guide)"], ["Interrupt", "open-drain, active low (product page)"],
        ["Board", "60.96 mm x 38.10 mm (product page)"]],
       ["Power it from 3.3 V (guide recommends 3.3 V via Qwiic or the 3.3V latch pins). Keep the I/O pins at that level.",
        "Every pin is an input after power-up. Send the configuration command first to make one an output (guide).",
        "INT is an open-drain active-low output (product page): it goes low when an input pin changes from its saved state (guide). It needs a pull-up on your side if your input has none.",
        "The 3.3V and GND pins on the terminals are the board's own rails: they are for powering sensors on the terminals, not a second power input to mix with another supply."],
       [("J9", ["GND", "3V3", "SDA", "SCL"]),
        ("J5", ["=INT@INT", "=P0@P0", "=P1@P1", "=GND T1@GND_T1"]),
        ("J8", ["=GND T2@GND_T2", "=P2@P2", "=P3@P3", "=3V3 T2@V33_T2"]),
        ("J1", ["=3V3 T3@V33_T3", "=P4@P4", "=P5@P5", "=GND T3@GND_T3"]),
        ("J6", ["=GND T4@GND_T4", "=P6@P6", "=P7@P7", "=3V3 T4@V33_T4"])],
       {"3V3": ("power", "3.3 V supply in. The chip's range is 1.65 V to 5.5 V and the guide recommends 3.3 V.", {"accepts": [1.65, 3.6]}),
        "INT": ("sig_out", "Interrupt output of the TCA9534 on a latch terminal (schematic net !INT). The product page calls it open-drain and active low.", {"drives_v": 0}),
        "P0": gp("I/O pin P0 of the TCA9534 on a latch terminal (schematic net P0). Input at power-on; you set it to output over I2C (guide)."),
        "P1": gp("I/O pin P1 of the TCA9534 on a latch terminal (schematic net P1)."),
        "P2": gp("I/O pin P2 of the TCA9534 on a latch terminal (schematic net P2)."),
        "P3": gp("I/O pin P3 of the TCA9534 on a latch terminal (schematic net P3)."),
        "P4": gp("I/O pin P4 of the TCA9534 on a latch terminal (schematic net P4)."),
        "P5": gp("I/O pin P5 of the TCA9534 on a latch terminal (schematic net P5)."),
        "P6": gp("I/O pin P6 of the TCA9534 on a latch terminal (schematic net P6)."),
        "P7": gp("I/O pin P7 of the TCA9534 on a latch terminal (schematic net P7)."),
        "GND T1": ("gnd", "Ground on latch terminal 1 (schematic net GND)."), "GND T2": ("gnd", "Ground on latch terminal 2 (schematic net GND)."),
        "GND T3": ("gnd", "Ground on latch terminal 3 (schematic net GND)."), "GND T4": ("gnd", "Ground on latch terminal 4 (schematic net GND)."),
        "3V3 T2": ("power", "The board's 3.3 V rail on latch terminal 2 (schematic net 3.3V), for powering things you wire to the terminals.", {"accepts": [1.65, 3.6]}),
        "3V3 T3": ("power", "The board's 3.3 V rail on latch terminal 3 (schematic net 3.3V).", {"accepts": [1.65, 3.6]}),
        "3V3 T4": ("power", "The board's 3.3 V rail on latch terminal 4 (schematic net 3.3V).", {"accepts": [1.65, 3.6]})},
       guide=LEARN + "sparkfun-qwiic-gpio-hookup-guide", accepts=(1.65, 3.6),
       datasheet=("TI TCA9534 datasheet (SparkFun copy)", CDN + "b/b/f/1/7/TCA9534.pdf", "the I/O expander chip"),
       extra_sources=[("SparkFun Qwiic GPIO Eagle schematic", sch(17047, "Qwiic_GPIO.sch"), "net name of every latch terminal pin (P0 to P7, !INT, 3.3V, GND)"),
                      ("SparkFun Qwiic GPIO schematic (PDF)", CDN + "2/e/4/6/c/SparkFun_Qwiic_GPIO_Schematic.pdf", "header pins")],
       expect="Expect 0x27 (a different address if the A0 to A2 jumpers were changed).",
       chip_text="The TCA9534 from Texas Instruments: an 8-bit I2C I/O expander with an interrupt output (guide).",
       note="The four latch-terminal pin lists follow the pad numbers of the Eagle file (J5, J8, J1, J6); their names are the net names in the Eagle schematic. The separate INT pad J7 carries the same net as J5 pin 1 and is not repeated.")

    # ------------------------------------------------------------ 4. Qwiic Power Switch
    bd(16740, "sparkfun-power-switch-qwiic", "Power Switch PCA9536 (SparkFun Qwiic)", "PCA9536",
       "A board that switches the power to the Qwiic devices plugged into its far side, over I2C, and can isolate their I2C bus. It also gives two spare GPIO pins.",
       [["I/O expander", "PCA9536, 4-bit I2C to parallel (product page)"], ["Operating voltage", "2.3 V to 5.5 V on the chip; Qwiic operation must be limited to 3.3 V (product page)"],
        ["I2C address", "0x41 (product page)"], ["Bus speed", "400 kHz fast I2C (product page)"], ["Extra GPIO", "2 pins (product page)"],
        ["Isolation", "PCA9306 dual bidirectional level translator used as a bus isolator (product page)"]],
       ["It is a 3.3 V board: the product page says Qwiic operation must be limited to 3.3 V.",
        "It has an input side and an output side. The input side goes to your microcontroller; the output side carries the switched 3.3 V and isolated I2C to the boards you want to turn off (schematic).",
        "Switching the power off removes 3.3 V from the output side, so I2C devices there stop answering until you switch it on again.",
        "GPIO1 and GPIO2 are the two unused pins of the PCA9536, broken out as extra inputs or outputs (product page)."],
       [("J2", ["GND", "3.3V@3V3", "SDA", "SCL"]),
        ("J4", ["=GND OUT@GND_OUT", "=3V3 OUT@VOUT", "=SDA OUT@SDA_OUT", "=SCL OUT@SCL_OUT"]), ("J5", ["GPIO1"]), ("J6", ["GPIO2"])],
       {"3.3V": ("power", "3.3 V supply in, on the input side (schematic net 3.3V). The product page limits Qwiic operation to 3.3 V.", {"accepts": [3.0, 3.6]}),
        "GND OUT": ("gnd", "Ground on the output side (schematic net GND, the same ground)."),
        "3V3 OUT": ("power", "The switched 3.3 V output (schematic net VOUT, from the MOSFET). It is on only when you switch it on over I2C.", {"volts": 3.3}),
        "SDA OUT": ("io", "I2C data on the output side (schematic net SDA_OUT), isolated from the input side by the PCA9306."),
        "SCL OUT": ("sig_out", "I2C clock on the output side (schematic net SCL_OUT), isolated from the input side by the PCA9306.", {"drives_v": 3.3}),
        "GPIO1": ("io", "Spare GPIO 1 of the PCA9536 (schematic net GPIO1)."),
        "GPIO2": ("io", "Spare GPIO 2 of the PCA9536 (schematic net GPIO2).")},
       guide=None, accepts=(3.0, 3.6),
       datasheet=("NXP PCA9536 datasheet (SparkFun copy)", CDN + "6/a/4/3/9/pca9536.pdf", "the I/O expander"),
       extra_sources=[("SparkFun Qwiic Power Switch Eagle schematic", sch(16740, "Qwiic Power Switch.sch"), "net names: input side (3.3V, SDA, SCL) and output side (VOUT, SDA_OUT, SCL_OUT), GPIO1, GPIO2"),
                      ("SparkFun Qwiic Power Switch schematic (PDF)", CDN + "2/e/5/4/7/Schematic.pdf", "header pins"),
                      ("NXP PCA9306 datasheet (SparkFun copy)", CDN + "d/2/f/7/c/pca9306.pdf", "the I2C isolator")],
       expect="Expect 0x41.",
       chip_text="The PCA9536 from NXP: a 4-bit I2C I/O expander that controls the power switch (product page).",
       note="Output-side names come from the Eagle schematic nets (J4 pins: GND, VOUT, SDA_OUT, SCL_OUT).")

    # ------------------------------------------------------------ 5. ZMOD4450
    bd(16677, "sparkfun-zmod4450-qwiic", "ZMOD4450 refrigeration gas sensor (SparkX Qwiic)", "ZMOD4450",
       "A gas sensor module from Renesas for the smells of food ripening or rotting: ethylene, trimethylamine and dimethyl sulfide. A SparkX experimental board.",
       [["Gases", "ethylene 0 to 10 ppm, trimethylamine 0 to 600 ppb, dimethyl sulfide 0 to 180 ppb (product page)"], ["Accuracy", "up to +/-15% with additional calibration (product page)"],
        ["Supply", "1.7 V to 3.6 V (product page)"], ["Environment", "0 to 25 C and 0 to 95 %RH (product page)"], ["I2C address", "0x32, 7-bit unshifted (product page)"]],
       ["It is a 3.3 V board (1.7 V to 3.6 V). Do not give it 5 V.",
        "The ZMOD4450 firmware is closed source. You need to create a Renesas account and accept their terms before you can get the programming information (product page).",
        "SparkFun gives no example code for this breakout, so an I2C scan is the only thing you can do out of the box (product page).",
        "SparkX products are experimental and come with no guarantees and no live technical support (product page)."],
       [("J1", ["=GND@GND", "=3V3@3V3", "=SDA@SDA", "=SCL@SCL"]), ("J3", ["=INT@INT", "=RST@RST"])],
       {"3V3": ("power", "3.3 V supply in (schematic net 3.3V, chip VDD). The product page gives 1.7 V to 3.6 V.", {"accepts": [1.7, 3.6]}),
        "INT": ("sig_out", "Interrupt output of the ZMOD4450 (schematic net INT)."),
        "RST": ("sig_in", "Reset input of the ZMOD4450, active low (schematic net !RST, datasheet RES_N).")},
       guide=None, accepts=(1.7, 3.6),
       datasheet=("Renesas/IDT ZMOD4450 datasheet (SparkFun copy)", CDN + "0/b/a/6/1/IDT_ZMOD4450-Datasheet_DST.pdf", "the module: INT, RES_N, SDA, SCL"),
       extra_sources=[("SparkFun ZMOD4450 Eagle schematic", sch(16677, "SparkFun Refrigerator Gas Sensor - ZMOD4450.sch"), "net names of the header pads (GND, 3.3V, SDA, SCL, INT, !RST)"),
                      ("SparkFun ZMOD4450 schematic (PDF)", CDN + "d/f/d/e/6/Qwiic_ZMOD4450_Breakout_Sch.pdf", "header pins")],
       expect="Expect 0x32.",
       chip_text="The ZMOD4450 from Renesas: a gas sensor module for refrigeration air quality (product page).",
       note="Header names come from the Eagle schematic nets; the silkscreen text on this board carries suffixes such as _P and _IO that are not part of the signal name.")

    # ------------------------------------------------------------ 6. ATECC608A
    bd(15838, "sparkfun-atecc608a-qwiic", "ATECC608A crypto co-processor (SparkFun Qwiic)", "ATECC608A",
       "A hardware security chip that stores secret keys and does encryption, signing and random numbers for you, over I2C. Used for authentication in IoT devices.",
       [["Operating voltage", "2.0 V to 5.5 V (default on the Qwiic system 3.3 V) (product page)"], ["Active current", "16 mA (product page)"], ["Memory", "10 Kb EEPROM for up to 16 keys (product page)"],
        ["Key length", "256-bit (product page)"], ["I2C address", "0x60 default (product page)"]],
       ["The complete ATECC608A datasheet is under NDA with Microchip, so the product page says no Arduino library or hookup guide is provided for this board; the datasheet summary is public.",
        "It is a Qwiic board, so give it 3.3 V (the default on the Qwiic system) even though the chip itself accepts 2.0 V to 5.5 V.",
        "Each chip has a guaranteed unique 72-bit serial number (product page).",
        "The product page lists the I2C address as configurable, with 0x60 the default."],
       [("J3", ["GND", "3V3", "SDA", "SCL"])],
       {"3V3": ("power", "3.3 V supply in. The chip accepts 2.0 V to 5.5 V and the Qwiic default is 3.3 V (product page).", {"accepts": [2.0, 3.6]})},
       guide=None, accepts=(2.0, 3.6),
       datasheet=("Microchip ATECC608A summary datasheet (SparkFun copy)", CDN + "d/5/c/c/a/ATECC608A-CryptoAuthentication-Device-Summary-Data-Sheet-DS40001977B.pdf", "the public summary of the chip"),
       extra_sources=[("SparkFun ATECC608A Qwiic schematic (PDF)", CDN + "c/7/e/b/e/Qwiic_ATECC608A_SCHEMATIC.pdf", "header pins")],
       expect="Expect 0x60.",
       chip_text="The ATECC608A from Microchip: a CryptoAuthentication secure element with 10 Kb of key storage (product page).")

    # ------------------------------------------------------------ 7. Alphanumeric display
    bd(16916, "sparkfun-alphanumeric-display-red-qwiic", "Alphanumeric display, red (SparkFun Qwiic)", "VK16K33",
       "A four-digit red 14-segment display that shows letters and numbers, driven over I2C. Several can be chained and given different addresses.",
       [["Display", "red 14-segment digits (product page)"], ["Operating voltage", "3.3 V (product page)"], ["Driver", "VK16K33 with 16-step dimming, 128 display patterns (product page)"],
        ["I2C addresses", "0x70 default, also 0x71, 0x72, 0x73 (product page and guide)"], ["Qwiic connectors", "2 (product page)"]],
       ["It is a 3.3 V board (product page). Do not give it 5 V.",
        "Two address jumpers choose between 0x70, 0x71, 0x72 and 0x73, so up to four boards can share one bus (guide).",
        "The driver also has a keypad scan matrix (13x3, product page), but the board does not break it out.",
        "The PTH pins are only I2C and power: GND, 3V3, SDA and SCL."],
       [("J3", ["=GND@GND", "=3V3@3V3", "=SDA@SDA", "=SCL@SCL"])],
       {"3V3": ("power", "3.3 V supply in (schematic net 3.3V). The product page gives 3.3 V as the operating voltage.", {"accepts": [3.0, 3.6]})},
       guide=LEARN + "sparkfun-qwiic-alphanumeric-display-hookup-guide", accepts=(3.0, 3.6),
       datasheet=("VK16K33 datasheet (SparkFun copy)", CDN + "c/8/7/2/5/VK16K33Datasheet.pdf", "the display driver"),
       extra_sources=[("SparkFun Qwiic Alphanumeric Display Eagle schematic", sch(16916, "Qwiic_Alphanumeric_Display.sch"), "net names of the J3 header (GND, 3.3V, SDA, SCL)"),
                      ("SparkFun Qwiic Alphanumeric Display schematic (PDF)", CDN + "c/7/2/8/a/Qwiic_Alphanumeric_Display.pdf", "header pins")],
       expect="Expect 0x70.",
       chip_text="The VK16K33 LED driver with I2C, which controls the 14-segment digits (product page).",
       note="The J3 header silkscreen is hard to read in the Eagle file, so the four names come from the schematic nets (GND, 3.3V, SDA, SCL).")


if __name__ == "__main__":
    run()
