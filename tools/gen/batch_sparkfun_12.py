"""Batch: SparkFun Qwiic boards, part 6 (sparkfun4 group, second run, round 15): light, humidity, pressure, PIR x2, GPS,
OLED, OpenLog, LED stick, flex glove controller.

    python batch_sparkfun_12.py <folder with <product id>.brd files>

Same method as batch_sparkfun_7.py: geometry and header labels from SparkFun's own Eagle .brd on github.com/sparkfun,
pinned to the commit in EG; facts from the SparkFun product page, the hookup guide and the chip datasheet.
"""
from batch_sparkfun_7 import bd, gh, EG, LEARN, CDN, RAWGH, Q33  # noqa: F401

EG.update({
    18354: ("SparkFun_Qwiic_LED_Stick", "50bdbbc7337922b885718b4de083cadc6d7c15e6", "Hardware/Qwiic LED Stick.brd"),
    14666: ("Qwiic_Flex_Glove_Controller", "98ef9c0e35209480c9cf1f5288c5c7142c99c8d5", "Hardware/Qwiic Flex Glove Controller.brd"),
    17374: ("Qwiic_PIR", "17b39a30d9ea2ae5aa8e94abd94721c7a31928aa", "Hardware/Qwiic_PIR.brd"),
    17375: ("Qwiic_PIR", "17b39a30d9ea2ae5aa8e94abd94721c7a31928aa", "Hardware/Qwiic_PIR.brd"),
    15164: ("Qwiic_OpenLog", "f3f6a3ec3f70fe4c14612b38fac360f26ee79a4c", "Hardware/Qwiic-OpenLog.brd"),
    15436: ("SparkFun_Ambient_Sensor_VEML6030", "3bd26752ab454b0edc459a4ec24953aff38f9807", "Hardware/SparkFun_Ambient_Light_Sensor_VEML6030.brd"),
    23453: ("SparkFun_Qwiic_OLED_1.3in", "fe1cef157c993c8265288fbccf211043df3708be", "Hardware/Qwiic_OLED_1.3in.brd"),
    14414: ("SparkFun_GPS_Breakout_XA1110_Qwiic", "7087523171f5af561265c4c265e2ac88ed164452", "Hardware/Qwiic GPS - Titan X1.brd"),
    15074: ("SparkFun_Humidity_Sensor_SHTC3", "89ecc1a11c2d0c3bbd8bc6224095ddf24aff0d09", "Hardware/SHTC3 Breakout.brd"),
    16476: ("MicroPressure_Sensor", "8dbe741d6e9372edd12e93c4f34f845914d4b4b4", "Hardware/SparkFun_MicroPressure_Sensor.brd"),
})

I2C_PU = "The I2C lines have pull-up resistors on the board (a jumper on the back); cut it if several boards share one bus (guide)."


def run():
    # ------------------------------------------------------------ 1. VEML6030
    bd(15436, "sparkfun-veml6030-qwiic", "VEML6030 ambient light sensor (SparkFun Qwiic)", "VEML6030",
       "A light sensor that reads brightness the way the human eye sees it, in lux, from a dark room to full sun, over I2C, with an interrupt when light crosses a limit.",
       [["Resolution", "16-bit (product page)"], ["Range", "0 to 120,796 lux depending on gain and integration time (guide)"], ["Supply", "2.5 V to 3.6 V (Vishay datasheet)"],
        ["Standby current", "0.5 uA typical (product page)"], ["I2C address", "0x48 default, 0x10 with the ADR jumper (guide)"], ["Board", "25.4 mm x 25.4 mm (Eagle file)"]],
       ["It is a 3.3 V part (2.5 V to 3.6 V, datasheet). Power it from 3V3 or Qwiic, never 5 V.",
        "The best range needs the right gain and integration time. The guide says to use gain 1/4 or 1/8 unless the sensor sits behind dark glass, or bright light saturates it.",
        "The address is 0x48 as shipped. Closing the ADR jumper on the back gives 0x10 (guide); two sensors on one bus need a Qwiic Mux.",
        I2C_PU],
       [("J3", ["GND", "3V3", "SDA", "SCL", "INT"])],
       {"3V3": ("power", "3.3 V supply in. The VEML6030 datasheet gives 2.5 V to 3.6 V.", {"accepts": [2.5, 3.6]}),
        "INT": ("sig_out", "Interrupt output: goes active when the light level crosses the high or low threshold you set (guide). It is only on the header, not in the Qwiic cable.")},
       guide=LEARN + "qwiic-ambient-light-sensor-veml6030-hookup-guide", accepts=(2.5, 3.6),
       datasheet=("Vishay VEML6030 datasheet (SparkFun copy)", CDN + "d/7/4/2/9/veml6030_datasheet.pdf", "supply range, address pin, interrupt"),
       extra_sources=[("SparkFun VEML6030 schematic (PDF)", CDN + "e/7/0/9/4/SparkFun_Ambient_Light_Sensor_VEML6030_Schem.pdf", "header pins")],
       expect="Expect 0x48 (0x10 if the ADR jumper was closed).",
       chip_text="The VEML6030 from Vishay: a 16-bit ambient light sensor with a filter that follows the eye's response (product page).")

    # ------------------------------------------------------------ 2. SHTC3
    bd(15074, "sparkfun-shtc3-qwiic", "SHTC3 humidity and temperature sensor (SparkFun Qwiic)", "SHTC3",
       "A small humidity and temperature sensor from Sensirion, made for battery devices, read over I2C.",
       [["Humidity", "0 to 100 %RH, typical accuracy +/-2 %RH (guide)"], ["Temperature", "-40 to +125 C, typical accuracy +/-0.2 C (guide)"], ["Supply", "1.62 V to 3.6 V (guide)"],
        ["I2C address", "0x70, fixed in hardware (guide)"], ["I2C pull-ups", "2.2 kOhm on the board (product page)"], ["Board", "25.4 mm x 25.4 mm (Eagle file)"]],
       ["It is a 3.3 V part (1.62 V to 3.6 V, guide). Do not give it 5 V.",
        "The address 0x70 cannot be changed, and it is also the default address of the Qwiic Mux, so the two clash unless you change the mux (guide).",
        "It reads humidity and temperature only. Do not mount it next to a warm part or the temperature will read high.",
        I2C_PU],
       [("J1", ["GND", "3.3V@3V3", "SDA", "SCL"])],
       {"3.3V": ("power", "3.3 V supply in. The guide says you can power it with 1.62 V to 3.6 V on this pin; 3.3 V regulated is recommended.", {"accepts": [1.62, 3.6]})},
       guide=LEARN + "sparkfun-humidity-sensor-breakout---shtc3-qwiic-hookup-guide", accepts=(1.62, 3.6),
       datasheet=("Sensirion SHTC3 datasheet (SparkFun copy)", CDN + "1/1/f/3/b/Sensirion_Humidity_Sensors_SHTC3_Datasheet.pdf", "chip specifications"),
       extra_sources=[("SparkFun SHTC3 schematic (PDF)", CDN + "8/7/2/5/2/SparkFun_Qwiic_Humidity_Temperature_SHTC3_Schematic.pdf", "header pins")],
       expect="Expect 0x70.",
       chip_text="The SHTC3 from Sensirion: a digital humidity and temperature sensor (guide).")

    # ------------------------------------------------------------ 3. MicroPressure
    bd(16476, "sparkfun-micropressure-qwiic", "MicroPressure sensor MPR (SparkFun Qwiic)", "MPR",
       "A Honeywell pressure sensor with a small tube port, for air and compatible liquids, with a calibrated range of 1 to 25 psi, read over I2C.",
       [["Range", "25 psi (172.37 kPa) absolute (product page)"], ["Maximum pressure", "60 psi (413.69 kPa) (product page)"], ["Accuracy", "+/-0.25 percent (product page)"],
        ["Supply", "1.8 V to 3.6 V (guide)"], ["I2C address", "0x18 (product page)"], ["Board", "25.4 mm x 25.4 mm (Eagle file)"]],
       ["It is a 3.3 V part with no regulator. The guide warns not to exceed the 3.6 V absolute maximum when you power it through the header.",
        "The sensor port is a 0.1 inch (2.5 mm) tube port: attach a tube with no leaks, and stay below 60 psi (product page).",
        "RESET is active low with a pull-up on the board; EOC (end of conversion) goes high when a reading is ready (guide).",
        I2C_PU],
       [("J3", ["GND", "3V3", "SDA", "SCL"]), ("J4", ["RESET", "EOC"])],
       {"3V3": ("power", "3.3 V supply in. The guide gives 1.8 V to 3.6 V and warns the 3.6 V absolute maximum.", {"accepts": [1.8, 3.6]}),
        "RESET": ("sig_in", "Reset input of the sensor, active low, with a 2.2 kOhm pull-up on the board. Not needed for normal use; pull it low to reset (guide)."),
        "EOC": ("sig_out", "End Of Conversion: goes high when a measurement is finished and ready to read (guide).")},
       guide=LEARN + "sparkfun-qwiic-micropressure-hookup-guide", accepts=(1.8, 3.6),
       datasheet=("Honeywell MPR series datasheet (SparkFun copy)", CDN + "2/e/8/0/9/honeywell-mpr-datasheet.pdf", "supply range, I2C address, EOC and reset"),
       extra_sources=[("SparkFun MicroPressure schematic (PDF)", CDN + "8/7/2/1/f/SparkFun_MicroPressure_Sensor_Schematic.pdf", "header pins")],
       expect="Expect 0x18.",
       chip_text="The Honeywell MPRLS0025PA00001A: a 25 psi piezoresistive silicon pressure sensor with a built-in converter (product page).",
       note="The tube port is drawn as a simple block.")

    # ------------------------------------------------------------ 4/5. Qwiic PIR 170 uA and 1 uA
    for pid, cid, chip, nm, spec_rows, ds, extra, settle in (
            (17374, "sparkfun-pir-170ua-qwiic", "EKMC4607112K", "PIR 170 uA (EKMC4607112K)",
             [["Sensor supply", "3.0 V to 6.0 V on the sensor (guide); the board runs it from 3.3 V"], ["Sensor current", "170 uA typical, 300 uA max (guide)"],
              ["Detection", "5 m detection distance, 90 x 90 degree area (product page)"]],
             ("Panasonic EKMC460711xK spec sheet (SparkFun copy)", CDN + "7/2/a/4/3/EKMC460711xK_Spec.pdf", "sensor characteristics"),
             "This is the 170 uA version: it works best on continuous power and senses a bit better than the 1 uA version (guide). The two boards are the same PCB; a solder pad east of the sensor marks the version.",
             "After power-up the sensor needs up to 30 s to settle (guide) before its output means anything."),
            (17375, "sparkfun-pir-1ua-qwiic", "EKMB1107112", "PIR 1 uA (EKMB1107112)",
             [["Sensor supply", "2.3 V to 4.0 V on the sensor (guide)"], ["Sensor current", "1 uA typical, 3 uA max (guide)"],
              ["Detection", "5 m detection distance, 90 x 90 degree area (product page)"]],
             ("Panasonic EKMB110711x spec sheet (SparkFun copy)", CDN + "c/e/8/7/5/EKMB110711x_Spec.pdf", "sensor characteristics"),
             "This is the 1 uA version, best for battery use; its detection range is a little shorter than the 170 uA version (guide). The two boards share one PCB.",
             "After power-up the sensor needs about 25 s typical and up to 210 s to settle (guide) before its output means anything.")):
        bd(pid, cid, f"Qwiic {nm}", chip,
           "A motion detector for a small area: a Panasonic infrared PIR sensor and an ATtiny84 that debounces it, keeps a queue of motion events and reports them over I2C, plus an interrupt pin.",
           spec_rows + [["I2C address", "0x12 default, 0x13 with the ADR jumper (product page)"], ["Board", "25.4 mm x 25.4 mm (Eagle file)"]],
           [extra,
            "The board is 3.3 V and the I2C pull-ups go to 3.3 V. Power it from 3V3 or Qwiic.",
            settle,
            "The INT pin is on the header only. It goes active when the ATtiny84 sees motion (guide), so you do not have to poll over I2C."],
           [("J1", ["SCL", "SDA", "3V3", "GND"]), ("J5", ["INT"])],
           {"3V3": ("power", "3.3 V supply in; the Qwiic PIR is normally powered at 3.3 V (guide).", {"accepts": [3.0, 3.6]}),
            "INT": ("sig_out", "Interrupt output: the board's firmware drives it when motion is detected (guide).")},
           guide=LEARN + "qwiic-pir-hookup-guide", accepts=(3.0, 3.6), datasheet=ds,
           extra_sources=[("SparkFun Qwiic PIR schematic (PDF)", CDN + "6/0/b/7/6/Qwiic_PIR-Schematic.pdf", "header pins")],
           expect="Expect 0x12 (0x13 if the ADR jumper was changed).",
           chip_text=f"The Panasonic {chip} PIR motion sensor, with an ATtiny84 beside it that talks I2C (guide).",
           note="The 2x3 programming header on the back and the sensor lens are drawn as simple shapes.")

    # ------------------------------------------------------------ 6. XA1110 GPS
    bd(14414, "sparkfun-xa1110-gps-qwiic", "XA1110 GPS breakout (SparkFun Qwiic)", "XA1110",
       "A small GPS and GLONASS receiver (MediaTek MT3333 inside a GTOP XA1110 module) that sends NMEA position data over I2C or serial, with a battery for fast restarts and a U.FL antenna connector.",
       [["I2C address", "0x10, fixed (guide)"], ["Supply", "3.3 V, regulated to 1.8 V to 3.6 V (guide)"], ["Current", "25 mA typical (guide)"],
        ["Start times", "hot 1 s, warm 5 s, cold 15 s (guide)"], ["Update rate", "1 Hz default, 0.1 to 10 Hz (guide)"], ["UART", "9600 bps default (guide)"],
        ["Sensitivity", "-148 dBm acquisition, -165 dBm tracking (guide)"]],
       ["It is a 3.3 V board. Its UART pins are 3.3 V too: do not connect them straight to a 5 V Uno's pins without a level shifter.",
        "It needs sky view. Indoors it will usually never get a fix; put the antenna near a window or use an external antenna on the U.FL connector.",
        "On I2C you read the NMEA text a few bytes at a time (the library's check, available and read calls) instead of a serial stream (guide).",
        "The RX and TX labels are the module's own: RX receives commands, TX sends GPS data (guide). Connect board TX to your RX."],
       [("J3", ["GND", "3.3V@3V3", "SDA", "SCL"]), ("J5", ["!INT@INT_N"]), ("J7", ["WAKE", "!RST@RST_N", "PPS", "RX", "TX"])],
       {"3.3V": ("power", "3.3 V supply in. The guide gives the operating voltage as 3.3 V, regulated to 1.8 V to 3.6 V.", {"accepts": [1.8, 3.6]}),
        "!INT": ("sig_out", "Interrupt output: goes low when NMEA data is ready, then back high after the packet is read (guide).", {"drives_v": 3.3}),
        "WAKE": ("sig_in", "Wake-up input (guide)."),
        "!RST": ("sig_in", "Reset input: pulling it low resets the module (guide)."),
        "PPS": ("sig_out", "One pulse per second output, once the receiver has a fix (guide).", {"drives_v": 3.3}),
        "RX": ("sig_in", "UART receive: the module's input for commands (guide). Connect your board's TX to it."),
        "TX": ("sig_out", "UART transmit: the module's output of GPS data, 9600 bps by default (guide).", {"drives_v": 3.3})},
       guide=LEARN + "sparkfun-gps-breakout---xa1110-qwiic-hookup-guide", accepts=(1.8, 3.6), interfaces=("I2C", "UART"),
       extra_sources=[("SparkFun Qwiic GPS Titan X1 schematic (PDF)", CDN + "4/e/b/c/c/Qwiic_GPS_-_Titan_X1_v10.pdf", "header pins")],
       expect="Expect 0x10.",
       chip_text="The XA1110 GPS module from GTOP, built on the MediaTek MT3333 chipset with SparkFun's firmware that enables I2C and serial together (product page).",
       note="The U.FL antenna connector and the RTC battery are drawn as simple boxes; the antenna itself is not modelled.")

    # ------------------------------------------------------------ 7. OLED 1.3 in
    bd(23453, "sparkfun-oled-1-3in-qwiic", "Qwiic OLED 1.3 in 128x64 (SparkFun)", "SSD1306",
       "A 1.3 inch monochrome OLED screen of 128 x 64 pixels on I2C, with its own text-drawing library, so it takes only two data wires.",
       [["Resolution", "128 x 64 pixels (guide)"], ["Panel", "34.5 mm x 23.0 mm x 1.4 mm (guide)"], ["I2C address", "0x3D default, 0x3C with the address jumper (guide)"],
        ["Supply", "3.3 V; do not exceed 3.3 V, there is no regulator (guide)"], ["I2C pull-ups", "2.2 kOhm on the board (guide)"]],
       ["Input voltage should not exceed 3.3 V: there is no regulator on the board (guide). Use 3V3 or Qwiic, not 5 V.",
        "The default address is 0x3D. Closing the address jumper on the back gives 0x3C (guide). Libraries often assume 0x3C, so scan first.",
        "The guide names the SSD1306 as the driver chip; a copy of the SH1106 datasheet is also in SparkFun's repository. Use SparkFun's Qwiic OLED library, which handles this board.",
        I2C_PU],
       [("J3", ["GND", "3V3", "SDA", "SCL"])],
       {"3V3": ("power", "3.3 V supply in. The guide says the input voltage should not exceed 3.3 V.", {"accepts": [3.0, 3.6]})},
       guide=RAWGH + EG[23453][0] + "/" + EG[23453][1] + "/docs/hardware_overview.md", accepts=(3.0, 3.6),
       datasheet=("Solomon Systech SSD1306 datasheet (SparkFun copy)", CDN + "1/2/7/8/7/SSD1306.pdf", "OLED driver chip"),
       extra_sources=[("SparkFun Qwiic OLED 1.3in schematic (PDF)", CDN + "9/6/d/8/c/SparkFun_Qwiic_OLED_1.3in_Schematic.pdf", "header pins")],
       expect="Expect 0x3D (0x3C if the address jumper was closed).",
       chip_text="The SSD1306-family OLED driver behind the 128 x 64 panel (guide).",
       guide_used_for="OLED, power, Qwiic connectors, address and I2C jumpers (the repository's hardware overview page)",
       note="The screen is drawn as a flat box; its exact outline is simplified.")

    # ------------------------------------------------------------ 8. Qwiic OpenLog
    bd(15164, "sparkfun-openlog-qwiic", "Qwiic OpenLog (SparkFun)", "ATMEGA328",
       "A data logger that writes whatever you send it over I2C to a microSD card, so a sensor project can keep a log without using a serial port.",
       [["Processor", "ATmega328 at 16 MHz with Optiboot (guide)"], ["Cards", "64 MB to 32 GB microSD, FAT16 or FAT32 (guide)"], ["I2C address", "0x2A default, 0x29 by jumper (product page)"],
        ["Idle current", "2 mA to 6 mA (guide)"], ["Writing current", "20 mA to 23 mA, depends on the card (guide)"], ["Logging speed", "up to 20,000 bytes per second at 400 kHz (product page)"],
        ["Board", "25.4 mm x 26.67 mm (Eagle file)"]],
       ["It is a 3.3 V board, and it draws 20 mA to 23 mA while writing (guide), more than a tiny sensor board. Power it from a supply that can deliver that.",
        "It stretches the I2C clock while the card is busy (guide). Some controllers, such as the ESP32, handle that badly; send and read one byte at a time if you see errors.",
        "The 6-pin FTDI header on the board is only for reprogramming the firmware (guide); logging goes through I2C.",
        "The card is read-and-written as ordinary files, but pull the card only when the STAT LED is quiet, or the file may be left open."],
       [("J3", ["GND", "3V3", "SDA", "SCL"])],
       {"3V3": ("power", "3.3 V supply in; the guide lists VCC input 3.3 V.", {"accepts": [3.0, 3.6]})},
       guide=LEARN + "qwiic-openlog-hookup-guide", accepts=(3.0, 3.6),
       extra_sources=[("SparkFun Qwiic OpenLog schematic (PDF)", CDN + "0/0/3/5/4/Qwiic-OpenLog.pdf", "header pins")],
       expect="Expect 0x2A (0x29 if the address jumper was changed).",
       chip_text="The ATmega328 microcontroller that runs the OpenLog firmware and talks to the microSD card (guide).",
       note="The 6-pin FTDI header and the SPI test points are not modelled as pins. The microSD socket is drawn as a box.")

    # ------------------------------------------------------------ 9. Qwiic LED Stick
    bd(18354, "sparkfun-led-stick-qwiic", "Qwiic LED Stick APA102C (SparkFun)", "ATTINY85",
       "A strip of ten APA102C RGB LEDs that you control over I2C: an ATtiny85 on the board handles the LED protocol, so you only send colours.",
       [["LEDs", "10 APA102C addressable LEDs (product page)"], ["I2C address", "0x23 default, 0x22 by jumper, changeable in software (product page)"],
        ["LED supply", "3.0 V to 5.5 V on the APA102C (guide)"], ["Daisy chain", "up to 10 sticks on one bus (product page)"], ["Board", "91.44 mm x 25.4 mm (Eagle file)"]],
       ["By default the LEDs run from the Qwiic 3.3 V. If you expect the LEDs to draw more than 600 mA, power them from the VIN pin and set the VLED jumper (product page, guide).",
        "The ATtiny85 and the LEDs run at 3.3 V logic (guide). Do not put 5 V on SDA or SCL.",
        "The CO and DO header on the far edge carries the APA102 clock and data, to add more LEDs at the end of the stick (guide). It is not an I2C pin.",
        "The strip does not remember colours when it loses power; send them again."],
       [("J7", ["SCL", "SDA", "3.3V@3V3", "GND"]), ("J5", ["VLED", "CO", "DO", "=GND END@GND_END"]), ("J1", ["VIN", "=GND VIN@GND_VIN"])],
       {"3.3V": ("power", "3.3 V supply in; powers the ATtiny85 and, by default, the LEDs (guide).", {"accepts": [3.0, 3.6]}),
        "VLED": ("power", "The LED supply pad of the header on the far edge (silkscreen VLED); the APA102C accepts 3.0 V to 5.5 V (guide). It is tied to the LEDs' supply; see the VLED jumper.", {"accepts": [3.0, 5.5]}),
        "CO": ("sig_out", "APA102 clock out, driven by the ATtiny85, for more LEDs at the end of the stick (guide).", {"drives_v": 3.3}),
        "DO": ("sig_out", "APA102 data out, driven by the ATtiny85, for more LEDs at the end of the stick (guide).", {"drives_v": 3.3}),
        "GND END": ("gnd", "Ground on the LED output header."),
        "VIN": ("power", "Dedicated LED power input for long chains (guide). Enable it by adjusting the VLED jumper; the APA102C accepts 3.0 V to 5.5 V.", {"accepts": [3.0, 5.5]}),
        "GND VIN": ("gnd", "Spare ground beside the VIN pad (guide).")},
       guide=LEARN + "qwiic-led-stick---apa102c-hookup-guide", accepts=(3.0, 3.6),
       datasheet=("Microchip ATtiny85 datasheet (SparkFun copy)", CDN + "6/4/3/e/6/Atmel-2586-AVR-8-bit-Microcontroller-ATtiny25-ATtiny45-ATtiny85_Datasheet.pdf", "the ATtiny85 that runs the I2C firmware"),
       extra_sources=[("SparkFun Qwiic LED Stick schematic (PDF)", CDN + "b/c/9/c/1/Qwiic_LED_Stick_-_Schematic.pdf", "header pins")],
       expect="Expect 0x23 (0x22 if the address jumper was closed).",
       chip_text="The ATtiny85 microcontroller that receives I2C commands and drives the ten APA102C LEDs (guide).",
       note="The ten LEDs are drawn as small boxes. The 2x3 programming pads on the back are not pins.")

    # ------------------------------------------------------------ 10. Flex glove controller
    bd(14666, "sparkfun-flex-glove-qwiic", "Qwiic Flex Glove Controller (SparkFun)", "ADS1015",
       "A small board with a 12-bit ADS1015 ADC that reads a flex sensor over I2C, made to be sewn into a glove so the fragile sensor tail can be rigidly mounted.",
       [["ADC", "ADS1015, 12-bit (guide)"], ["Chip supply", "2.0 V to 5.5 V (guide)"], ["Pin supply range", "2.2 V to 3.6 V on the 3.3V pin (guide)"],
        ["I2C address", "0x48 default; 0x49, 0x4A, 0x4B by jumper (guide)"], ["Sample rate", "128 Hz to 3.3 kHz (guide)"]],
       ["The product is retired from SparkFun's catalog (product page), so this is for reference or for people who own one.",
        "It reads a flex sensor only if you solder one on. The flex sensor's fragile bend point must not be creased where it meets the board (guide).",
        "The address is picked by wiring the ADDR jumper to GND, VCC, SDA or SCL (0x48, 0x49, 0x4A, 0x4B). Four boards fill every address of the ADS1015 (guide).",
        I2C_PU],
       [("J3", ["SDA", "SCL"]), ("J4", ["GND", "3.3V@3V3"])],
       {"3.3V": ("power", "3.3 V supply in; the guide says it should be between 2.2 V and 3.6 V.", {"accepts": [2.2, 3.6]})},
       guide=LEARN + "qwiic-flex-glove-controller-hookup-guide", accepts=(2.2, 3.6),
       datasheet=("TI ADS1015 datasheet (SparkFun copy)", CDN + "1/8/1/0/d/ads1015.pdf", "the ADC chip"),
       extra_sources=[("SparkFun Qwiic Flex Glove Controller schematic (PDF)", CDN + "c/b/9/4/7/SparkFun_Qwiic_Flex_Glove_Controller.pdf", "header pins")],
       expect="Expect 0x48.",
       chip_text="The ADS1015 from Texas Instruments: a 12-bit I2C analog to digital converter (guide).",
       note="The flex sensor solder pads and sewing holes are exact positions but are not modelled as pins.")


if __name__ == "__main__":
    run()
