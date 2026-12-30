"""Batch: SparkFun Qwiic sensor breakouts, part 2 (sparkfun4 group, round 15).

    python batch_sparkfun_8.py <folder with <product id>.brd files>

Same method as batch_sparkfun_7.py (whose EG table pins each Eagle file to a commit on github.com/sparkfun).
"""
from batch_sparkfun_7 import bd, gh, EG, LEARN, CDN, RAWGH, Q33  # noqa: F401


def hw(pid, name="hardware_overview"):
    return RAWGH + EG[pid][0] + "/" + EG[pid][1] + "/docs/" + name + ".md"


def run():
    # ------------------------------------------------------------ 1. VL53L5CX ToF imager
    bd(18642, "sparkfun-vl53l5cx-qwiic", "VL53L5CX ToF imager (SparkFun Qwiic)", "VL53L5CX",
       "A time-of-flight sensor from ST that measures distance in a grid of 4x4 or 8x8 zones at once, up to 4 m, so it sees a coarse depth picture instead of one number.",
       [["Zones", "4x4 or 8x8 separate zones (product page)"], ["Range", "up to 400 cm (product page)"], ["Frame rate", "up to 60 Hz (product page)"],
        ["Light source", "940 nm VCSEL, 63 degree diagonal field of view (product page)"], ["Operating voltage", "3.3 V (product page)"],
        ["I2C address", "0x52 (product page; ST's datasheet calls it the device 8-bit address)"], ["Board", "25.4 x 25.4 mm (Eagle file)"]],
       ["It is a 3.3 V board (product page). Do not give it 5 V.",
        "The 0x52 on the product page is the 8-bit write address (ST datasheet: 'device 8-bit address of 0x52'). Arduino's Wire library uses 7-bit addresses, so an I2C scan reports the same device as 0x29.",
        "INT is open drain by default and ST says it needs a 47 kOhm pull-up to the I/O supply (datasheet); check your host input has one.",
        "The board also has pads for LPn, I2C reset and the chip supplies; they are left out of this model, and the Qwiic cable is all you need."],
       [("J3", ["GND", "3V3", "SDA", "SCL"]), ("J5", ["INT"])],
       {"3V3": ("power", "3.3 V supply in. The product page gives 3.3 V as the operating voltage.", {"accepts": [3.0, 3.6]}),
        "INT": ("sig_out", "Interrupt output. The datasheet says it defaults to an open-drain output and needs a pull-up to the I/O supply; the sensor's low-power mode can wake the host through it (product page).", {"drives_v": 0})},
       guide=None, accepts=(3.0, 3.6),
       datasheet=("ST VL53L5CX datasheet (SparkFun repo copy)", gh(18642, "Documents/vl53l5cx Datasheet.pdf"), "pin description (INT open drain, LPn, I2C_RST), supply options, 8-bit device address 0x52"),
       extra_sources=[("SparkFun VL53L5CX Qwiic schematic (PDF)", CDN + "9/d/3/f/e/SparkFun_Qwiic_ToF_Imager_-_VL53L5CX_Schematic.pdf", "header pins")],
       expect="Expect 0x29 (the 7-bit form of the 0x52 on the product page).",
       chip_text="The VL53L5CX from STMicroelectronics: a multizone time-of-flight sensor with a 940 nm VCSEL emitter (product page).",
       note="The VDDIO, VDDA, LP and RST pads of the Eagle file are not modelled as pins.")

    # ------------------------------------------------------------ 2/3. TMF8820 and TMF8821
    for pid, cid, chip, zones in ((19036, "sparkfun-tmf8820-qwiic", "TMF8820", "3x3"), (19037, "sparkfun-tmf8821-qwiic", "TMF8821", "4x4")):
        bd(pid, cid, f"{chip} dToF imager (SparkFun Qwiic)", "TMF882",
           f"A direct time-of-flight multizone distance sensor from ams OSRAM: it reads {zones} zones at once, from 10 mm to 5 m, over I2C.",
           [["Zones", f"{zones} configurable multi-zone (product page)"], ["Range", "10 mm to 5000 mm at 30 Hz (product page)"], ["Light source", "Class 1 940 nm VCSEL (product page)"],
            ["Operating voltage", "2.7 V to 3.6 V, typically 3.3 V via Qwiic (product page)"], ["Current", "8 uA standby, 57 mA active (product page)"],
            ["I2C address", "0x41 (product page)"], ["Board", "25.4 x 25.4 mm (Eagle file)"]],
           ["It is a 3.3 V board (2.7 V to 3.6 V on the product page). Do not give it 5 V.",
            "It draws 57 mA while measuring and 8 uA in standby (product page), which matters on a battery.",
            "INT is an open-drain output on the chip (datasheet): it needs a pull-up if your input does not have one.",
            f"The TMF8820 and TMF8821 boards share a layout; this part is the {chip} board with {zones} zones."],
           [("J6", ["GND", "3V3", "SDA", "SCL"]), ("J1", ["EN", "GP1", "GP0", "INT"])],
           {"3V3": ("power", "3.3 V supply in. The product page gives 2.7 V to 3.6 V.", {"accepts": [2.7, 3.6]}),
            "EN": ("sig_in", "Enable pin (the chip's EN). The product page lists it as a pin for direct hardware control."),
            "GP1": ("io", "General purpose pin GPIO1 of the chip (datasheet pin GPIO1). Leave it alone unless you use it."),
            "GP0": ("io", "General purpose pin GPIO0 of the chip (datasheet: default tristate, connect to GND if not used)."),
            "INT": ("sig_out", "Interrupt output. The datasheet calls it an open-drain output.", {"drives_v": 0})},
           guide=None, accepts=(2.7, 3.6),
           datasheet=("ams OSRAM TMF8820/21/28 datasheet (SparkFun repo copy)", gh(pid, "Documents/TMF882X_DataSheet.pdf"), "pin list (EN, GPIO0, GPIO1, INT open drain, SDA, SCL)"),
           extra_sources=[("SparkFun dToF TMF882X schematic (PDF)", CDN + ("2/a/c/3/f/SparkFun_dToF-TMF8820_Schematic.pdf" if pid == 19036 else "6/8/1/a/3/SparkFun_dToF-TMF8821_Schematic.pdf"), "header pins")],
           expect="Expect 0x41.",
           chip_text=f"The {chip} from ams OSRAM: a direct time-of-flight sensor with an integrated 940 nm VCSEL emitter (product page).")

    # ------------------------------------------------------------ 4. AK9753
    bd(14349, "sparkfun-ak9753-qwiic", "AK9753 human presence sensor (SparkFun Qwiic)", "AK9753",
       "A four-channel infrared sensor from AKM that senses warm bodies such as people up to about 3 m away, and tells you which side they are on.",
       [["Channels", "four infrared channels, 16-bit readings (product page)"], ["Voltage", "1.7 V to 3.3 V (product page); operating voltage 3.3 V (guide)"], ["Operating temperature", "-30 to 85 C (guide)"],
        ["Current", "10 uA typical, 100 uA max (guide)"], ["Detection range", "3 m (guide)"], ["I2C address", "0x64 default, 0x65 or 0x67 with jumpers (guide)"], ["Board", "25.4 x 25.4 mm (Eagle file)"]],
       ["It is a 3.3 V part (guide). Do not give it 5 V.",
        "The two address jumpers set the I2C address: 0x64 as shipped, 0x65 and 0x67 with other settings (guide table).",
        "Cutting jumper JP8 on the back disables the interrupt (guide). INT then never moves.",
        "In switch mode the INT pin goes high when the difference between two channels passes a threshold set in the chip's EEPROM (guide)."],
       [("J3", ["GND", "3.3V", "SDA", "SCL"]), ("J5", ["!INT"])],
       {"3.3V": ("power", "3.3 V supply in. The product page lists 1.7 V to 3.3 V and the guide lists the operating voltage as 3.3 V.", {"accepts": [1.7, 3.3]}),
        "!INT": ("sig_out", "Interrupt output. The guide says it goes high when data is ready and pulls low after the data is read; in switch mode it goes high on a presence threshold. The silkscreen labels it !INT.")},
       guide=LEARN + "qwiic-human-presence-sensor-ak9753-hookup-guide", accepts=(1.7, 3.3),
       datasheet=("AKM AK9753 datasheet (SparkFun copy)", CDN + "6/7/9/8/e/AK9753_DS.pdf", "the chip itself"),
       extra_sources=[("SparkFun AK9753 schematic and board files (PDF)", CDN + "3/8/c/3/2/AK9753_Human_Movement_Sensor.pdf", "header pins")],
       expect="Expect 0x64 (0x65 or 0x67 with the address jumpers changed).",
       chip_text="The AK9753 from AKM: four infrared sensors in one package for sensing the presence and movement of people (guide).")

    # ------------------------------------------------------------ 5. MAX30101
    bd(16474, "sparkfun-max30101-qwiic", "MAX30101 photodetector (SparkFun Qwiic)", "MAX30101",
       "An optical sensor with red, infrared and green LEDs and a photodetector in one package. It reads pulse and blood oxygen on a fingertip, or senses smoke particles.",
       [["LEDs", "red, IR and green with a built-in photodetector (product page)"], ["ADC", "18-bit, data rate up to 3200 sps (product page)"], ["FIFO", "32 element buffer (product page)"],
        ["Temperature sensor", "0.0625 C resolution (product page)"], ["I2C address", "0x57, factory set (product page)"], ["Supply", "3.3 V on the board; the chip runs from 1.8 V and its LEDs from 5.0 V, both made on board (product page, datasheet)"],
        ["Board", "25.4 x 25.4 mm (Eagle file)"]],
       ["It is a 3.3 V board (guide: the Qwiic system runs on 3.3 V). Do not give it another voltage.",
        "The 0x57 address is factory set and cannot be changed (guide).",
        "The board makes the chip's 1.8 V and the LEDs' 5 V itself (product page: onboard 1.8 V regulation and a 5 V step-up converter).",
        "SparkFun states the product is not intended to diagnose or treat any condition (guide)."],
       [("J1", ["GND", "3.3V", "SDA", "SCL"]), ("J4", ["INT"])],
       {"3.3V": ("power", "3.3 V supply in (guide: the breakout pins are 3.3V and GND, and the Qwiic system runs on 3.3 V).", {"accepts": [3.0, 3.6]}),
        "INT": ("sig_out", "Interrupt output, broken out for triggered events (guide). The guide says an INT jumper holds it up through 4.7 kOhm.")},
       guide=LEARN + "sparkfun-photodetector-max30101-hookup-guide", accepts=(3.0, 3.6),
       datasheet=("Maxim MAX30101 datasheet (SparkFun copy)", CDN + "8/1/c/9/0/MAX30101_Datasheet.pdf", "1.8 V supply and 5.0 V LED supply"),
       extra_sources=[("SparkFun MAX30101 Qwiic schematic (PDF)", CDN + "e/a/e/d/f/SparkFun_MAX30101_Qwiic_Schematic.pdf", "header pins")],
       expect="Expect 0x57.",
       chip_text="The MAX30101 from Maxim: a pulse oximetry and heart rate module with red, IR and green LEDs and a photodetector (product page).",
       parts_extra=[("boost", "5 V step-up converter", "A small step-up converter that makes the 5 V the chip's LEDs run on from the board's 3.3 V (product page).", "U3")])

    # ------------------------------------------------------------ 6. ENS160 + BME280 combo
    bd(22858, "sparkfun-ens160-bme280-qwiic", "ENS160 + BME280 environmental combo (SparkFun Qwiic)", "ENS160",
       "Two environmental sensors on one board: an ENS160 air-quality sensor (TVOC, eCO2, AQI) and a BME280 for temperature, humidity and pressure, sharing one I2C bus.",
       [["ENS160 address", "0x53 default, 0x52 alternate (guide)"], ["ENS160 output", "AQI 1 to 5, eCO2 400 to 65,000 ppm, TVOC 0 to 65,000 ppb (guide)"],
        ["BME280 address", "0x77 default, 0x76 alternate (guide)"], ["BME280 humidity", "0% to 100% RH, +/-3% from 20% to 80% RH (guide)"],
        ["BME280 pressure", "30,000 Pa to 110,000 Pa, +/-100 Pa absolute (guide)"], ["Supply", "3.3 V; the board regulates 1.8 V for the ENS160 and logic is 3.3 V (guide)"],
        ["Board", "25.4 x 25.4 mm (Eagle file)"]],
       ["It is a 3.3 V board (guide). Do not give it 5 V.",
        "Two chips on one bus: an I2C scan shows two addresses, the ENS160 at 0x53 and the BME280 at 0x77 (guide).",
        "Only I2C is broken out, not SPI, even though both chips can do SPI (guide).",
        "The INT pin belongs to the ENS160 and is active when low (guide); the BME280 has no interrupt pin on this board."],
       [("J4", ["GND", "3V3", "SDA", "SCL"]), ("INT", ["INT"])],
       {"INT": ("sig_out", "Interrupt output of the ENS160. The guide says it is active when the pin is low.")},
       guide=hw(22858), accepts=(3.0, 3.6),
       datasheet=("ScioSense ENS160 datasheet (SparkFun copy)", CDN + "3/c/7/5/5/SC-001224-DS-7-ENS160-Datasheet.pdf", "the chip itself"),
       extra_sources=[("SparkFun ENS160/BME280 schematic (PDF)", "https://docs.sparkfun.com/SparkFun_Environmental_Combo_Breakout_ENS160_BME280_QWIIC/assets/board_files/SparkFun_ENS160_BME280_Breakout_Schematic_V11.pdf", "header pins")],
       expect="Expect 0x53 (ENS160) and 0x77 (BME280).",
       chip_text="The ENS160 from ScioSense: a metal-oxide gas sensor with on-chip algorithms for TVOC, eCO2 and air quality index (guide).",
       guide_used_for="ENS160 and BME280 characteristics, power, interrupt pin (the guide's hardware overview page)",
       parts_extra=[("bme280", "BME280 sensor", "The Bosch BME280, right of the ENS160 on the board: temperature, humidity and barometric pressure (guide).", "U3")],
       reg=("U1", "AP2127K 1.8 V regulator", "Makes the ENS160's 1.8 V supply from the 3.3 V rail (guide)."))

    # ------------------------------------------------------------ 7. TMAG5273
    bd(23880, "sparkfun-tmag5273-qwiic", "TMAG5273 3D Hall-effect sensor (SparkFun Qwiic)", "TMAG5273",
       "A three-axis magnetic sensor from TI for position, knob and angle sensing with a magnet, over I2C. It also has a built-in angle calculation.",
       [["Magnetic range", "+/-40 mT or +/-80 mT (product page)"], ["Operating voltage", "1.7 to 3.6 V (product page)"], ["Current", "2.3 mA active, 1 uA wake-up/sleep, 5 nA sleep (product page)"],
        ["Rotational accuracy", "+/-0.5 degree per 360 degree rotation (product page)"], ["I2C address", "0x35 default (product page)"], ["Operating temperature", "-40 to 125 C (product page)"],
        ["Board", "25.4 x 25.4 mm (Eagle file)"]],
       ["It is a 3.3 V part. The guide says users may find the sensor unresponsive below 2.3 V and recommends 2.3 to 3.6 V.",
        "The sensor has no software reset. The DISABLE pin lets you power-cycle just this sensor without cutting power to the other Qwiic devices (guide); the board also has a tactile switch for it.",
        "The red PWR LED can glow dimly at a voltage too low for the sensor to run (guide), so a lit LED does not prove the sensor works.",
        "The INT pin's pull-up is switched by the INT jumper (guide)."],
       [("J3", ["GND", "3V3", "SDA", "SCL", "DISABLE", "INT"])],
       {"3V3": ("power", "3.3 V supply in. The sensor's listed range is 1.7 to 3.6 V; the guide recommends 2.3 to 3.6 V.", {"accepts": [1.7, 3.6]}),
        "DISABLE": ("sig_in", "Resets the TMAG5273 by switching its power without interrupting the Qwiic supply (guide). Leave it alone for normal use."),
        "INT": ("sig_out", "Interrupt output of the TMAG5273: configurable to trigger on a wake-up/threshold setting or a new measurement (guide). The INT jumper removes its pull-up.")},
       guide=hw(23880), accepts=(1.7, 3.6),
       datasheet=("TI TMAG5273 datasheet (SparkFun copy)", "https://docs.sparkfun.com/SparkFun_Qwiic_Hall_Effect_Sensor_TMAG5273/assets/component_documentation/tmag5273.pdf", "the chip itself"),
       extra_sources=[("SparkFun TMAG5273 1x1 schematic (PDF)", "https://docs.sparkfun.com/SparkFun_Qwiic_Hall_Effect_Sensor_TMAG5273/assets/board_files/schematic-1x1.pdf", "header pins")],
       expect="Expect 0x35.",
       chip_text="The TMAG5273 from Texas Instruments: a low-power 3D Hall-effect sensor with an angle calculation engine (guide).",
       guide_used_for="TMAG5273 features, power, DISABLE pin and jumpers (the guide's hardware overview page)")

    # ------------------------------------------------------------ 8. STHS34PF80
    bd(22494, "sparkfun-sths34pf80-qwiic", "STHS34PF80 presence and motion sensor (SparkFun Qwiic)", "STHS34PF80",
       "An ST infrared sensor that detects whether a person is present or moving up to about 4 m away, by their body heat, with detection algorithms built in.",
       [["Voltage range", "1.7 to 3.6 V (product page)"], ["Current draw", "10 uA (product page)"], ["Optical wavelength", "5 to 20 um (product page)"],
        ["Range", "4 m for objects 70 x 25 cm (product page)"], ["Field of view", "80 degrees (product page)"], ["Output data rate", "0.25 to 30 Hz (product page)"],
        ["I2C address", "0x5A default (product page)"], ["Board", "25.4 x 25.4 mm (Eagle file)"]],
       ["It is a 3.3 V part (1.7 to 3.6 V). The Qwiic system runs on 3.3 V (guide).",
        "To use SPI instead of I2C, CS must be pulled low at power-up (guide); with CS left alone the chip stays on I2C.",
        "By default the INT pin signals that data is ready; the detection mode can trigger it too (guide).",
        "It senses heat, not a picture: it will not tell you who or what is there, only that something warm is present or moving."],
       [("J3", ["GND", "3V3", "SDA", "SCL", "CS", "INT"])],
       {"3V3": ("power", "3.3 V supply in. The chip's range is 1.7 to 3.6 V (guide).", {"accepts": [1.7, 3.6]}),
        "CS": ("sig_in", "SPI chip select. The guide says CS must be low at boot-up to enable SPI; leave it alone for I2C."),
        "INT": ("sig_out", "Interrupt output. The guide says by default it signals that data is available; the detection mode can also trigger it.")},
       guide=hw(22494), accepts=(1.7, 3.6), interfaces=("I2C", "SPI"),
       datasheet=("ST STHS34PF80 datasheet (SparkFun copy)", "https://docs.sparkfun.com/SparkFun_Qwiic_Human_Presence_Sensor-STHS34PF80/assets/component_documentation/sths34pf80.pdf", "the chip itself"),
       extra_sources=[("SparkFun STHS34PF80 1x1 schematic (PDF)", "https://docs.sparkfun.com/SparkFun_Qwiic_Human_Presence_Sensor-STHS34PF80/assets/board_files/schematic-1x1.pdf", "header pins")],
       expect="Expect 0x5A.",
       chip_text="The STHS34PF80 from STMicroelectronics: an infrared presence and motion sensor (a thermopile) with built-in detection (product page).",
       guide_used_for="STHS34PF80 power, I2C and SPI pins, interrupt pin (the guide's hardware overview page)")

    # ------------------------------------------------------------ 9/10. FS3000-1005 and FS3000-1015
    for pid, cid, chip, flow in ((18377, "sparkfun-fs3000-1005-qwiic", "FS3000-1005", "0 to 7.23 m/s"), (18768, "sparkfun-fs3000-1015-qwiic", "FS3000-1015", "0 to 15 m/s")):
        bd(pid, cid, f"{chip} air velocity sensor (SparkFun Qwiic)", "FS3000",
           f"A MEMS air flow sensor from Renesas that measures wind speed through its small opening, {flow}, over I2C.",
           [["Air flow range", flow + " (product page)"], ["Accuracy", "5% of the full-scale flow range (product page)"], ["Resolution", "12-bit (product page)"],
            ["Input voltage", "2.7 to 3.3 V (product page)"], ["Current", "10 mA average (product page)"], ["I2C address", "0x28 (product page)"], ["Board", "25.4 x 25.4 mm (Eagle file)"]],
           ["It is a 3.3 V part (2.7 to 3.3 V on the product page). Do not give it 5 V.",
            "The product page lists three jumpers on the board: LED, I2C and ADC-REF. Leave them as shipped unless you know why you need to change them.",
            "The two versions (FS3000-1005 and FS3000-1015) share a board: only the flow range differs. This part is the " + chip + ".",
            "The 0x28 address is fixed, so two on one bus need an I2C multiplexer."],
           [("J5", ["GND", "3.3V", "SDA", "SCL"])],
           {"3.3V": ("power", "3.3 V supply in. The product page gives 2.7 to 3.3 V.", {"accepts": [2.7, 3.3]})},
           guide=None, accepts=(2.7, 3.3),
           datasheet=("Renesas FS3000 datasheet (SparkFun copy)", CDN + "c/9/f/8/3/REN_FS3000_DST_20220531.pdf", "pin descriptions: VIN supply, SDA, SCL, GND"),
           extra_sources=[("SparkFun Qwiic FS3000 schematic (PDF)", CDN + "7/7/7/2/0/SparkFun_Qwiic_FS3000_1X1.pdf", "header pins")],
           expect="Expect 0x28.",
           chip_text=f"The Renesas FS3000 air velocity module ({chip}): a thermopile MEMS sensor in a small ducted housing (product page).",
           note="The two ADC reference pads (VCM and ADCR) are not modelled as pins.")


if __name__ == "__main__":
    run()
