"""Batch: SparkFun Qwiic boards, part 4 (sparkfun4 group, round 15): IMU combo, RTC, RFID, EEPROM, buzzer, haptic driver.

    python batch_sparkfun_10.py <folder with <product id>.brd files>

Same method as batch_sparkfun_7.py. The ISM330DHCX + MMC5983MA header names were checked against the net names
in SparkFun's own Eagle schematic (SparkFun_9DoF_ISM330DHCX-MMC5983MA.sch, same commit as the .brd).
"""
from batch_sparkfun_7 import bd, gh, EG, LEARN, CDN, RAWGH, Q33  # noqa: F401

EG.update({
    19895: ("SparkFun_Qwiic_9DoF-ISM330DHCX-MMC5983MA", "9c8121b2a3b32cf7ad2fb8e96421352465194578", "Hardware/SparkFun_9DoF_ISM330DHCX-MMC5983MA.brd"),
    14558: ("Qwiic_RTC_Module", "7a591ec26134ed17d743fb25d70210e18e025673", "Hardware/RTC-Module.brd"),
    15191: ("SparkFun_Qwiic_RFID_ID-XXLA", "78989e5954a674eb3848a7ec43b353622003aab9", "Hardware/Qwiic RFID - IDXXLA.brd"),
    18355: ("Qwiic_EEPROM_Breakout", "2643fccfadcff198a5ff1045f0bd650f0c1c1a5a", "Hardware/Qwiic EEPROM.brd"),
    24474: ("SparkFun_Qwiic_Buzzer", "c6be60f1dea6db2bfb4b55cf7b543160fb68c8b6", "Hardware/SparkFun_Qwiic_Buzzer.brd"),
    17590: ("Qwiic_Haptic_Driver_DA7280", "f80f04f1061224f3cf482133ea2c13ca03d3e08d", "Hardware/Qwiic_Haptic_Driver_DA7280.brd"),
})


def run():
    # ------------------------------------------------------------ 1. 9DoF ISM330DHCX + MMC5983MA
    bd(19895, "sparkfun-9dof-ism330dhcx-mmc5983ma-qwiic", "9DoF IMU ISM330DHCX + MMC5983MA (SparkFun Qwiic)", "ISM330DHCX",
       "A nine-axis motion sensor: an ST accelerometer and gyroscope plus a MEMSIC magnetometer (compass) on one board, over I2C.",
       [["Accelerometer", "+/-2/4/8/16 g (product page)"], ["Gyroscope", "+/-125 to +/-4000 dps (product page)"], ["Magnetometer", "+/-8 G full scale, 18-bit, 0.4 mG RMS noise (product page)"],
        ["ISM330DHCX supply", "1.71 V to 3.6 V (product page)"], ["MMC5983MA supply", "2.8 V to 3.6 V (product page)"],
        ["I2C addresses", "ISM330DHCX 0x6B default or 0x6A; MMC5983MA 0x30 (product page)"], ["Board", "25.4 x 25.4 mm (Eagle file)"]],
       ["It is a 3.3 V board: the magnetometer needs 2.8 V to 3.6 V (product page). Do not give it 5 V.",
        "Two chips share the I2C bus, so a scan finds two addresses: 0x6B (or 0x6A) for the IMU and 0x30 for the magnetometer.",
        "The pads labelled POCI, ACS, MCS, MINT, INT1, INT2, SDX and SCX only matter for SPI or the sensor-hub mode. Leave them alone for plain I2C use.",
        "Keep the board away from magnets and steel when you use the compass: they bend the field the MMC5983MA measures."],
       [("JP1", ["POCI", "ACS", "SCL", "SDA", "3V3", "GND"]), ("JP3", ["INT1", "INT2", "MINT", "MCS", "SDX", "SCX"])],
       {"POCI": ("sig_out", "SPI data out. The schematic net is POCI/SA0: it joins the data-out pin of both chips (the ISM330DHCX's SDO/SA0 and the MMC5983MA's SDO), so it also sets the IMU's lowest address bit."),
        "ACS": ("sig_in", "SPI chip select of the ISM330DHCX (schematic net !ISM_CS!). Leave it alone for I2C."),
        "SCL": ("sig_in", "I2C clock (schematic net SCL/SCK), shared by both chips. Also on both Qwiic connectors."),
        "SDA": ("io", "I2C data (schematic net SDA/PICO), shared by both chips. Also on both Qwiic connectors."),
        "3V3": ("power", "3.3 V supply in. The magnetometer needs 2.8 V to 3.6 V and the IMU 1.71 V to 3.6 V (product page).", {"accepts": [2.8, 3.6]}),
        "INT1": ("sig_out", "First interrupt output of the ISM330DHCX (schematic net ISM_INT1)."),
        "INT2": ("sig_out", "Second interrupt output of the ISM330DHCX (schematic net ISM_INT2). The ISM330DHCX guide says INT2 can also be an input in sensor-hub mode."),
        "MINT": ("sig_out", "Interrupt output of the MMC5983MA magnetometer (schematic net MAG_INT)."),
        "MCS": ("sig_in", "SPI chip select of the MMC5983MA (schematic net !MAG_CS!). Leave it alone for I2C."),
        "SDX": ("io", "Data of the ISM330DHCX's second I2C bus for sensor-hub mode (schematic net SDX, ISM330DHCX pin SDX)."),
        "SCX": ("io", "Clock of the ISM330DHCX's second I2C bus for sensor-hub mode (schematic net SCX, ISM330DHCX pin SCX).")},
       guide=None, accepts=(2.8, 3.6), interfaces=("I2C", "SPI"),
       datasheet=("ST ISM330DHCX datasheet (SparkFun copy)", CDN + "d/4/6/d/f/ism330dhcx_Datasheet.pdf", "the IMU chip"),
       extra_sources=[("SparkFun 9DoF ISM330DHCX/MMC5983MA Eagle schematic", gh(19895, "Hardware/SparkFun_9DoF_ISM330DHCX-MMC5983MA.sch"), "net names of every header pin (JP1 and JP3)"),
                      ("MEMSIC MMC5983MA datasheet (SparkFun copy)", CDN + "a/b/7/7/2/19921-09102019_MMC5983MA_Datasheet_Rev_A-1635338.pdf", "the magnetometer chip"),
                      ("SparkFun 9DoF IMU schematic (PDF)", CDN + "b/0/e/4/9/SparkFun_9DoF_ISM330DHCX-MMC5983MA.pdf", "header pins")],
       expect="Expect 0x6B (the IMU) and 0x30 (the magnetometer).",
       chip_text="The ISM330DHCX from STMicroelectronics: a 3D accelerometer and gyroscope (product page).",
       parts_extra=[("mag", "MMC5983MA magnetometer", "The MEMSIC MMC5983MA three-axis magnetometer: the compass half of this board (product page).", "U2")],
       note="Header names come from the Eagle schematic's nets on each header pad.")

    # ------------------------------------------------------------ 2. RV-1805 RTC
    bd(14558, "sparkfun-rv1805-rtc-qwiic", "RV-1805 real time clock (SparkFun Qwiic)", "RV-1805",
       "A very low power real time clock that keeps time from a supercapacitor instead of a battery, on I2C. It can wake or switch the power of your project on a schedule.",
       [["Operating voltage", "1.6 V to 3.6 V at start-up, 1.5 V to 3.6 V while keeping time (guide)"], ["Time accuracy", "+/-2.0 ppm (guide)"], ["Current", "22 nA typical (guide)"],
        ["Operating temperature", "-40 C to 85 C (guide)"], ["I2C address", "0x69 (guide; the product page writes it as the 8-bit 0xD2)"], ["Backup", "supercapacitor, hypothetically about 35 days of timekeeping (guide)"],
        ["Board", "25.4 x 25.4 mm (Eagle file)"]],
       ["It is a 3.3 V board: the guide's pin table says the 3.3V pin should be between 1.95 V and 3.6 V.",
        "The product page writes the address as 0xD2, which is the 8-bit form. The guide gives the 7-bit address 0x69, which is what an Arduino scan shows.",
        "The supercapacitor keeps time for about 35 days at best (guide); a coin cell can be added if you need longer.",
        "PSW is an output that can switch power to another board (guide), not a power input."],
       [("J3", ["GND", "3.3V", "SDA", "SCL"]), ("J4", ["!RST", "!INT", "PSW"])],
       {"3.3V": ("power", "3.3 V supply in. The guide says it should be between 1.95 V and 3.6 V.", {"accepts": [1.95, 3.6]}),
        "!RST": ("sig_out", "Reset output, active low (guide pin table). It is an output of the board."),
        "!INT": ("sig_out", "Interrupt output, active low (guide). Also configurable as a square wave up to 32.768 kHz."),
        "PSW": ("sig_out", "Power switch output, a digital output that is capable of switching power on an external microcontroller (guide).")},
       guide=LEARN + "qwiic-real-time-clock-module-rv-1805-hookup-guide", accepts=(1.95, 3.6),
       datasheet=("Micro Crystal RV-1805-C3 datasheet (SparkFun copy)", CDN + "1/8/9/e/2/RV-1805-C3.pdf", "the RTC module"),
       extra_sources=[("SparkFun Qwiic RTC module schematic (PDF)", CDN + "5/7/0/4/6/SparkFun-Qwiic-RTC-Module.pdf", "header pins")],
       expect="Expect 0x69.",
       chip_text="The RV-1805 real time clock module from Micro Crystal, with a built-in crystal (product page).",
       note="The battery/supercapacitor connector footprint BT1 is through-hole and is not drawn as a separate part.")

    # ------------------------------------------------------------ 3. Qwiic RFID ID-XXLA
    bd(15191, "sparkfun-rfid-idxxla-qwiic", "RFID reader for ID-3LA/12LA/20LA modules (SparkFun Qwiic)", "ATTINY",
       "A board that plugs an ID Innovations 125 kHz RFID reader module into I2C: it stores the IDs of the tags it reads and tells you over I2C, with an interrupt pin and a buzzer.",
       [["Supply", "3.3 V via Qwiic (product page)"], ["Reader modules", "ID-3LA, ID-12LA or ID-20LA, 125 kHz tags (guide)"], ["Read range", "ID-12LA 12 cm, ID-20LA 18 cm, ID-3LA about 30 cm with an external antenna (guide)"],
        ["I2C address", "0x13 default, 0x14 with the ADR jumper (product page and guide)"], ["Board", "25.4 mm x 31.5 mm (product page)"]],
       ["It is a 3.3 V board (guide: a 3.3 V system). Do not give it 5 V.",
        "The reader module is not included with the board: you plug in an ID-3LA, ID-12LA or ID-20LA (guide), with the side with fewer pins into the header with fewer pins.",
        "Library version matters: as of v1.2.0 of SparkFun's library the default address is 0x13 and the alternate 0x14. Older versions used 0x7D and 0x7C (guide).",
        "To use the interrupt you must solder or connect the INT pin yourself (guide); the Qwiic cable does not carry it."],
       [("J3", ["GND", "3V3", "SDA", "SCL"]), ("J5", ["INT"])],
       {"3V3": ("power", "3.3 V supply in. The guide says the board is a 3.3 V system and can be powered through the 3V3 pin on the header.", {"accepts": [3.0, 3.6]}),
        "INT": ("sig_out", "Interrupt output: the guide uses it to say a tag was read. The INT jumper on the board can cut it.")},
       guide=LEARN + "sparkfun-qwiic-rfid-idxxla-hookup-guide", accepts=(3.0, 3.6),
       datasheet=("ID Innovations ID-3LA/12LA/20LA datasheet (SparkFun copy)", CDN + "0/1/6/7/b/ID-3_12_20LA_en__V2.01_20200526.pdf", "the reader modules that plug into the board"),
       extra_sources=[("SparkFun Qwiic RFID ID-XXLA schematic (PDF)", CDN + "1/2/6/f/9/Qwiic_RFID_-_IDXXLA-Sch_v10_commit_ef1acfd.pdf", "header pins")],
       expect="Expect 0x13 (0x14 if the ADR jumper was closed).",
       chip_text="The ATtiny microcontroller on the board that talks to the reader module and speaks I2C (Eagle file).",
       note="The reader module header and the ANT pads are not modelled as pins.")

    # ------------------------------------------------------------ 4. Qwiic EEPROM 512 kbit
    bd(18355, "sparkfun-eeprom-cat24c512-qwiic", "CAT24C512 512 kbit EEPROM (SparkFun Qwiic)", "CAT24C512",
       "A 512 kilobit (64 kilobyte) EEPROM that keeps its data with the power off, on I2C. Up to eight can share one bus.",
       [["Memory", "512 Kbit, 128-byte page write buffer (product page)"], ["Endurance", "1,000,000 program/erase cycles, data retention 100 years (product page)"],
        ["Power", "3.3 V (product page)"], ["Current", "1 mA reading, 1.8 mA to 2.5 mA writing (product page)"],
        ["I2C address", "0x50 default, 0x51 to 0x57 selectable (product page)"], ["Board", "25.4 x 25.4 mm (Eagle file)"]],
       ["It is a 3.3 V board (product page). Do not give it 5 V.",
        "Pulling WP high stops all writes and protects the whole memory (guide). Leave it low or unconnected to write.",
        "Writes take a few milliseconds after the page is sent: wait for the chip to answer again before the next write.",
        "The address jumpers on the board choose one of eight addresses, so you can add several boards (product page)."],
       [("J5", ["SCL", "SDA", "3.3V", "GND"]), ("J1", ["WP"])],
       {"3.3V": ("power", "3.3 V supply in. The product page gives 3.3 V as the power.", {"accepts": [3.0, 3.6]}),
        "WP": ("sig_in", "Write protect. The guide says pulling WP high inhibits all writes and protects the entire memory.")},
       guide=LEARN + "qwiic-eeprom-hookup-guide", accepts=(3.0, 3.6),
       datasheet=("onsemi CAT24C512 datasheet", "https://www.onsemi.com/pub/Collateral/CAT24C512-D.PDF", "the EEPROM chip: write protect, addresses"),
       extra_sources=[("SparkFun Qwiic EEPROM schematic (PDF)", CDN + "3/a/1/b/f/Qwiic_EEPROM_Schematic.pdf", "header pins")],
       expect="Expect 0x50 (0x51 to 0x57 if the address jumpers were changed).",
       chip_text="The CAT24C512 from onsemi: a 512 kilobit I2C EEPROM with a 128-byte page write buffer (product page).",
       note="The header pad order is SCL, SDA, 3.3V, GND, as in the Eagle file.")

    # ------------------------------------------------------------ 5. Qwiic Buzzer
    bd(24474, "sparkfun-buzzer-qwiic", "Buzzer (SparkFun Qwiic)", "ATTINY",
       "A magnetic buzzer you control over I2C: you tell it a pitch, a duration and one of seven volume levels, and a small ATtiny84 does the rest.",
       [["Recommended input voltage", "3.3 V (product page)"], ["Microcontroller", "ATtiny84 with custom firmware (product page)"], ["I2C address", "0x34 default (product page)"],
        ["Pull-ups", "2.2 kOhm on SDA and SCL (guide)"], ["Loudness", "7 levels; about 95 mA at full volume (guide)"], ["Board", "25.4 x 25.4 mm (Eagle file)"]],
       ["It is a 3.3 V board: the guide recommends a clean 3.3 V and says the logic levels are 3.3 V.",
        "At full volume the buzzer takes about 95 mA (guide), a lot for a weak 3.3 V supply.",
        "You can also make a sound without I2C by grounding the TRIG pin (product page).",
        "The RST pin is the microcontroller's reset line; leave it alone unless you are programming the ATtiny84 (guide)."],
       [("J1", ["SCL", "SDA", "3V3", "GND"]), ("J6", ["RST", "TRIG", "GND"])],
       {"3V3": ("power", "3.3 V supply in. The guide recommends 3.3 V and says the net should only get a clean 3.3 V signal.", {"accepts": [3.0, 3.6]}),
        "RST": ("sig_in", "Reset of the ATtiny84, broken out on the board edge (product page lists reset among the PTH pads)."),
        "TRIG": ("sig_in", "Trigger pin (product page): grounding it makes the buzzer sound without any Arduino. The guide notes it is also the SPI POCI line used when programming the ATtiny84.")},
       guide=RAWGH + EG[24474][0] + "/" + EG[24474][1] + "/docs/hardware_overview.md", accepts=(3.0, 3.6),
       datasheet=("CUI Devices CBT-09427-SMT-TR magnetic buzzer datasheet", "https://docs.sparkfun.com/SparkFun_Qwiic_Buzzer/assets/component_documentation/cbt-09427-smt-tr.pdf", "the buzzer"),
       extra_sources=[("SparkFun Qwiic Buzzer schematic (PDF)", "https://docs.sparkfun.com/SparkFun_Qwiic_Buzzer/assets/board_files/SparkFun_Qwiic_Buzzer_Schematic_V10.pdf", "header pins")],
       expect="Expect 0x34.",
       chip_text="The ATtiny84 microcontroller that reads I2C commands and drives the buzzer with a PWM signal (guide).",
       guide_used_for="power, buzzer, ATtiny84 and Qwiic/I2C sections (the guide's hardware overview page)",
       parts_extra=[("buzzer", "Magnetic buzzer", "The CUI CBT-09427-SMT-TR magnetic buzzer: a small coil that vibrates a metal disc, driven through transistors (guide).", "LS1")])

    # ------------------------------------------------------------ 6. Qwiic Haptic Driver DA7280
    bd(17590, "sparkfun-haptic-da7280-qwiic", "Haptic driver DA7280 with LRA motor (SparkFun Qwiic)", "DA7280",
       "A vibration (haptic) driver with a tiny linear resonant actuator motor soldered on, controlled over I2C, for buzz feedback in wearables and controllers.",
       [["Motor", "1x built-in LRA vibration motor (product page)"], ["Recommended input", "3.3 V; the chip can take 2.8 V to 5.5 V (guide)"], ["I2C address", "0x4A (guide)"],
        ["Logic level", "VDDIO is tied to 3V3/VDD on this board (guide)"], ["Board", "outline taken from the Eagle file"]],
       ["It is a 3.3 V board: the guide recommends 3.3 V. The datasheet allows 2.8 V to 5.5 V on the chip, but the board ties the logic level to the same pad.",
        "A second way to drive the motor is a PWM signal on the GPI0 pin after the chip is set to PWM mode (guide).",
        "The guide says the datasheet recommends grounding GPI0, GPI1 and GPI2 when they are unused.",
        "The interrupt output is optional: you only wire INT if your code uses it (guide)."],
       [("J3", ["GND", "3V3", "SDA", "SCL"]), ("J4", ["GPI0", "GPI1", "GPI2", "INT"])],
       {"3V3": ("power", "3.3 V supply in (labelled 3V3/VDD in the guide). The guide recommends 3.3 V and says the chip can run from 2.8 V to 5.5 V.", {"accepts": [2.8, 3.6]}),
        "GPI0": ("sig_in", "General purpose input GPI0 of the DA7280. The guide uses it as the PWM input when the chip is set to PWM mode."),
        "GPI1": ("sig_in", "General purpose input GPI1 of the DA7280 (guide: recommended grounded in the datasheet when unused)."),
        "GPI2": ("sig_in", "General purpose input GPI2 of the DA7280 (guide: recommended grounded in the datasheet when unused)."),
        "INT": ("sig_out", "Optional interrupt output of the DA7280 (guide).")},
       guide=LEARN + "qwiic-haptic-driver-da7280-hookup-guide", accepts=(2.8, 3.6),
       datasheet=("Dialog DA7280 datasheet (SparkFun copy)", CDN + "a/e/d/1/9/da7280_datasheet_3v0.pdf", "the driver chip"),
       extra_sources=[("SparkFun Qwiic Haptic DA7280 schematic (PDF)", CDN + "7/f/2/5/3/SparkFun_Qwiic_Haptic_Motor_Driver_DA7280_Schematic.pdf", "header pins"),
                      ("G1040003D LRA vibration motor datasheet", CDN + "d/0/4/c/d/G1040003D.pdf", "the motor")],
       expect="Expect 0x4A.",
       chip_text="The DA7280 from Dialog Semiconductor: a haptic driver for LRA and ERM motors (guide).",
       note="The LRA motor M1 is through-hole castellated and is not drawn as a separate part.")


if __name__ == "__main__":
    run()
