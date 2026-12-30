"""Batch: SparkFun Qwiic sensor breakouts, part 1 (sparkfun4 group, round 15).

    python batch_sparkfun_7.py <folder with <product id>.brd files>

Geometry and header labels come from SparkFun's own Eagle .brd files on github.com/sparkfun/<repo>/Hardware,
pinned to the commit in EG below (the file is named <product id>.brd in the folder given). Facts come from the
SparkFun product page, the hookup guide (or the guide's markdown in the repo's docs/ folder) and the chip datasheet.
Shared helpers come from batch_sparkfun_1.py. EG and bd() are also used by batch_sparkfun_8..10.
"""
import sys
import os

from common import S, pin, part, emit, UNO          # noqa: F401
from batch_sparkfun_1 import board, STD, norm, Q33  # noqa: F401

SRC = sys.argv[1] if len(sys.argv) > 1 else "."
LEARN = "https://learn.sparkfun.com/tutorials/"
CDN = "https://cdn.sparkfun.com/assets/"
RAWGH = "https://raw.githubusercontent.com/sparkfun/"

# product id -> (github repo, pinned commit, path of the .brd inside the repo)
EG = {
    20170: ("SparkFun_Qwiic_Pressure_Sensor_BMP581", "6930241063938e0c3a6b49960bbec4178cf310d6", "Hardware/Qwiic 1x1/SparkFun_Pressure_Sensor_BMP581_Qwiic.brd"),
    19096: ("Qwiic_Environmental_Sensor_BME688", "5edfc65e8dcb8d7a70e3810bbef42226bbbdb9cc", "Hardware/Qwiic_BME688.brd"),
    21221: ("SparkFun_Qwiic_Barometer_LPS28DFW", "b012d97cd56bf5a8a2a540c1f81aa75693716141", "Hardware/Qwiic 1x1/SparkFun_Qwiic_Barometer_LPS28DFW.brd"),
    18365: ("SparkFun_Qwiic_CO2_Sensor_SCD4X", "cc7038afb5866ae185909394f119b9622c563c26", "Hardware/SCD40/SparkFun_Qwiic_CO2_Sensor_SCD40.brd"),
    18366: ("SparkFun_Qwiic_CO2_Sensor_SCD4X", "cc7038afb5866ae185909394f119b9622c563c26", "Hardware/SCD41/SparkFun_Qwiic_CO2_Sensor_SCD41.brd"),
    19764: ("SparkFun_Qwiic_6DoF_ISM330DHCX", "f848874e34e034c00f4e4b8a50d073738f87817b", "Hardware/Qwiic/SparkFun_6DoF_ISM330DHCX.brd"),
    22397: ("SparkFun_Qwiic_6DoF_BMI270", "c8bb01b27e91e4985eb9d526cc59eb7421a08bbb", "Hardware/Qwiic 1x1/SparkFun_Qwiic_6DoF_BMI270.brd"),
    17871: ("Qwiic_KX13X", "ba21595631d4ae07b4a7ffea6b1e4826ace2783b", "Hardware/Qwiic_KX13X.brd"),
    17589: ("Qwiic_KX13X", "ba21595631d4ae07b4a7ffea6b1e4826ace2783b", "Hardware/Qwiic_KX13X.brd"),
    18993: ("SparkFun_Qwiic_Distance_Sensor-VL53L4CD", "ce6e486fc6c8711b7bd5d1111597bd7c8a209409", "Hardware/SparkFun_Qwiic_Distance - VL53L4CD.brd"),
    18642: ("SparkFun_Qwiic_ToF_Imager_VL53L5CX", "19e97f0da7e9000c6e4a611269aca6bcc13f093f", "Hardware/SparkFun Qwiic ToF Imager - VL53L5CX.brd"),
    19036: ("SparkFun_Qwiic_dToF_Imager-TMF882X", "740270a20d78007335bffadc37cc784e1ea64e54", "Hardware/TMF8820/SparkFun_dToF-TMF8820.brd"),
    19037: ("SparkFun_Qwiic_dToF_Imager-TMF882X", "740270a20d78007335bffadc37cc784e1ea64e54", "Hardware/TMF8821/SparkFun_dToF-TMF8821.brd"),
    14349: ("Qwiic_Human_Presence_Sensor_Breakout_AK9753", "bba6d9cf4ac79bd573f39fae4c4ac378468edfe0", "Hardware/AK9753 Human Movement Sensor.brd"),
    16474: ("SparkFun_Photodetector_Breakout_MAX30101_Qwiic", "854e0efe4b5f3f37585929201035b5f90c2cb1bc", "Hardware/SparkFun_MAX30101_Qwiic.brd"),
    22858: ("SparkFun_Environmental_Combo_Breakout_ENS160_BME280_QWIIC", "f268b703dbc4f751e621dbbfca2c8875c3241058", "Hardware/SparkFun_ENS160_BME280_Breakout.brd"),
    23880: ("SparkFun_Qwiic_Hall_Effect_Sensor_TMAG5273", "d07050cddc7b813a3a273d384f90ada5aa5a642f", "Hardware/1x1/Qwiic_Hall_Effect_Sensor_TMAG5273.brd"),
    22494: ("SparkFun_Qwiic_Human_Presence_Sensor-STHS34PF80", "44ec023fd380eabd9e093a2e3a7bcab193ad5a97", "Hardware/1U/SparkFun_Qwiic_Presence_STHS34PF80.brd"),
    18377: ("SparkFun_Air_Velocity_Sensor_FS3000_Qwiic", "a79ea391757d5452738816461a08b6070625e795", "Hardware/SparkFun_Qwiic_FS3000.brd"),
    18768: ("SparkFun_Air_Velocity_Sensor_FS3000_Qwiic", "a79ea391757d5452738816461a08b6070625e795", "Hardware/SparkFun_Qwiic_FS3000.brd"),
    18521: ("SparkFun_Digital_Temperature_Sensor_Breakout_AS6212_Qwiic", "31cb105d70fa07023cc52af5751763bbcf8a5098", "Hardware/Sparkfun_AS6212_Qwiic.brd"),
    14844: ("Qwiic_IR_Array_MLX90640", "035dccca8460e6320ef446646534df33f39546f3", "Hardware/sparkfun-mlx90640-qwiic-breakout.brd"),
    14568: ("Qwiic_GRIDEye", "465f70b1e79fbb3b3d0d95e501549b212098c5de", "Hardware/Qwiic_Grideye.brd"),
    14571: ("Qwiic_Magnetometer_MLX90393", "9167ef00efc6b20c69a5dd715c359d926beadd56", "Hardware/Qwiic_MLX90393_Magnetometer.brd"),
    14587: ("Qwiic_Accelerometer_MMA8452Q", "06ba5d10b21cc80587420c7c02cbcea12b0caaa2", "Hardware/Qwiic_Accelerometer-MMA8452Q.brd"),
    21208: ("SparkFun_Qwiic_Accelerometer_BMA400", "2751c15eec8f50759e3414337c0133b55b9c19d1", "Hardware/Qwiic 1x1/SparkFun_Qwiic_Accelerometer_BMA400.brd"),
    15334: ("SparkFun_Qwiic_12_Bit_ADC_-_4_Channel_ADS1015", "55cca07b538b2c613d5f3e2119e8593b06a65cd0", "Hardware/SparkFun_Qwiic_12_Bit_ADC_-_4_Channel_ADS1015.brd"),
    19662: ("SparkFun_Qwiic_Pressure_Sensor_BMP384", "1c8760b268bb4a6e29c42cfcd8dbe696ea46ce3a", "Hardware/Qwiic 1x1/BMP384 Breakout.brd"),
    24805: ("SparkFun_Ultrasonic_Distance_Sensor-Qwiic", "05adcfd6fd2df8c31e4cee1ac57febd16a0ee829", "Hardware/SparkFun_Ultrasonic_Sensor.brd"),
}


def gh(pid, path):
    """URL of a file in the product's repo at the pinned commit."""
    repo, sha, _ = EG[pid]
    return f"{RAWGH}{repo}/{sha}/{path.replace(' ', '%20')}"


def bd(pid, cid, name, chip, summary, specs, gotchas, rows, pins, **kw):
    """board() with the Eagle file pinned to the commit in EG (raw.githubusercontent.com)."""
    repo, sha, path = EG[pid]
    kw.setdefault("eagle_zip", gh(pid, path))
    board(cid, pid, repo, os.path.basename(path), name, chip, summary, specs, gotchas, rows, pins, src_dir=SRC, **kw)


def run():
    # ------------------------------------------------------------ 1. BMP581 pressure sensor
    bd(20170, "sparkfun-bmp581-qwiic", "BMP581 pressure sensor (SparkFun Qwiic)", "BMP581",
       "A precise absolute air-pressure sensor from Bosch on I2C. It resolves pressure down to a 1/64 pascal, so it can show a height change of a few centimetres.",
       [["Pressure range", "30 to 125 kPa (product page)"], ["Pressure accuracy", "absolute, +/-0.5 hPa max (product page)"],
        ["Supply", "1.71 to 3.6 V sensor range; the board runs it at 3.3 V (guide)"], ["Output data rate", "0.125 to 240 Hz in Normal mode (product page)"],
        ["I2C address", "0x47 default, 0x46 with the ADR jumper moved (product page)"], ["Board", "25.4 x 25.4 mm (Eagle file)"]],
       ["It is a 3.3 V part. The guide says the BMP581 runs at 3.3 V logic: use the 3V3 pin or a Qwiic connector, never 5 V.",
        "Moving the ADR jumper to the open position (no pad connected) switches the board to SPI, and I2C stops working (guide).",
        "The INT pin is only on the 0.1 inch header, not in the Qwiic cable.",
        "This is the standard 1 inch board. The Micro version is I2C-only and has no SDO, CSB or ADR pins (guide)."],
       [("J3", ["GND", "3V3", "SDI/SDA@SDA", "SCK/SCL@SCL", "SDO/ADR@ADR", "CSB", "INT"])],
       {"3V3": ("power", "3.3 V supply in. The sensor accepts 1.71 to 3.6 V (guide), and the board runs it at 3.3 V.", {"accepts": [1.71, 3.6]}),
        "SDI/SDA": ("io", "I2C data (SDA). The same pad is SDI, the SPI data input, when the board is set to SPI. Also on both Qwiic connectors."),
        "SCK/SCL": ("sig_in", "I2C clock (SCL). The same pad is SCK, the SPI clock, in SPI mode. Also on both Qwiic connectors."),
        "SDO/ADR": ("io", "SPI data out (SDO) in SPI mode. In I2C mode the ADR jumper sets the address (0x47 default, 0x46 alternate, guide). Leave it alone for I2C."),
        "CSB": ("sig_in", "SPI chip select. For I2C leave it unconnected: the board's CSB jumper pulls it to 3.3 V through 10 kOhm (guide), which keeps the chip in I2C mode."),
        "INT": ("sig_out", "Interrupt output. The guide's Interrupts example uses it for the out-of-range alert. Push-pull or open-drain and the polarity are set in software (datasheet).")},
       guide=LEARN + "qwiic-pressure-sensor-bmp581-hookup-guide", accepts=(1.71, 3.6), interfaces=("I2C", "SPI"),
       datasheet=("Bosch BMP581 datasheet (SparkFun copy)", CDN + "9/a/4/4/f/BMP581-Datasheet.pdf", "CSB selects I2C or SPI, interrupt pin options, supply range"),
       extra_sources=[("SparkFun BMP581 schematic (PDF)", CDN + "0/8/a/7/a/SparkFun_Pressure_Sensor_BMP581_Qwiic-Schematic.pdf", "header pins and jumpers")],
       expect="Expect 0x47 (0x46 if the ADR jumper was moved).",
       chip_text="The BMP581 from Bosch Sensortec: an absolute pressure and temperature sensor in a 2 mm square package (guide).")

    # ------------------------------------------------------------ 2. BME688 environmental sensor
    bd(19096, "sparkfun-bme688-qwiic", "BME688 environmental sensor (SparkFun Qwiic)", "BME688",
       "A Bosch sensor that measures air temperature, humidity, pressure and gases (VOCs and similar) in one chip, over I2C or SPI. A drop-in step up from the BME680.",
       [["Measures", "temperature, relative humidity, barometric pressure and gas (product page)"], ["Supply", "1.71 to 3.6 V, typically 3.3 V with the Qwiic cable (product page)"],
        ["Temperature", "-40 to +85 C, +/-1.0 C (product page)"], ["Humidity", "0% to 100%, +/-3%RH (product page)"],
        ["Pressure", "300 hPa to 1100 hPa, +/-60 Pa (product page)"], ["I2C address", "0x76 default, 0x77 (product page)"], ["Board", "25.4 x 25.4 mm (Eagle file)"]],
       ["It is a 3.3 V part (1.71 to 3.6 V on the product page). Do not give it 5 V.",
        "The gas reading is not a concentration number by itself: it is a resistance that Bosch's BSEC2 software turns into air-quality values (product page).",
        "SDO sets the I2C address (datasheet: GND gives 0x76, VDDIO gives 0x77). If you change it, the scan finds a different address.",
        "CSB must stay at the supply level for I2C (datasheet). To use SPI you cut the CSB and ADR jumpers on the board (guide); pulling CSB low once switches the chip to SPI until power is cycled (datasheet)."],
       [("J3", ["SCL", "SDI@SDA", "3V3", "GND", "CSB", "SDO"])],
       {"SCL": ("sig_in", "I2C clock (SCL), also the SPI clock. Also on both Qwiic connectors."),
        "SDI": ("io", "I2C data (SDA, labelled SDI on this board), also the SPI data input. Also on both Qwiic connectors."),
        "3V3": ("power", "3.3 V supply in. The chip accepts 1.71 to 3.6 V (product page).", {"accepts": [1.71, 3.6]}),
        "CSB": ("sig_in", "Chip select for SPI. The datasheet says CSB tied to the supply level selects I2C and pulled low selects SPI; on this board a CSB jumper (closed as shipped) holds it for I2C (guide). Leave it alone for I2C."),
        "SDO": ("io", "SPI data out. In I2C mode it sets the lowest address bit (datasheet: GND = 0x76, supply = 0x77).")},
       guide=LEARN + "sparkfun-environmental-sensor-breakout---bme68x-qwiic-hookup-guide", accepts=(1.71, 3.6), interfaces=("I2C", "SPI"),
       datasheet=("Bosch BME688 datasheet (SparkFun repo copy)", gh(19096, "Documents/bme688-datasheet.pdf"), "interface selection by CSB, SDO sets the I2C address, supply range"),
       extra_sources=[("SparkFun BME688 schematic (PDF)", CDN + "1/2/c/0/1/qwiic_bme688_schematic.pdf", "header pins")],
       expect="Expect 0x76 (0x77 if SDO is tied high).",
       chip_text="The BME688 from Bosch: temperature, humidity, pressure and gas sensing in one 3 x 3 mm package (product page).")

    # ------------------------------------------------------------ 3. LPS28DFW barometer
    bd(21221, "sparkfun-lps28dfw-qwiic", "LPS28DFW waterproof barometer (SparkFun Qwiic)", "LPS28DFW",
       "An absolute pressure sensor from ST with a gel-filled metal lid, so the sensing element can sit in or under water. Good for water depth and weather work.",
       [["Pressure ranges", "260 to 1260 hPa or 260 to 4060 hPa, selectable (product page)"], ["Pressure accuracy", "0.5 hPa absolute (product page)"],
        ["Supply", "1.7 to 3.6 V; the breakout runs it at 3.3 V (guide)"], ["Output data rate", "1 to 200 Hz (product page)"],
        ["I2C address", "0x5C default, 0x5D alternate (product page)"], ["Board", "25.4 x 25.4 mm (Eagle file)"]],
       ["Only the sensor's gel cap is waterproof. The rest of the board is bare, so you must coat the board before it gets wet (guide).",
        "It is a 3.3 V part: do not give it 5 V. The I2C pull-ups go to 3.3 V through the I2C jumper (10 kOhm).",
        "To use the 0x5D address, cut the ADR jumper trace and bridge to the 0x5D pad; open completely, the ADR header pin picks the address (guide).",
        "The standard board has the ADR and INT pins on its header. The Micro board has only INT."],
       [("J3", ["GND", "3V3", "SDA", "SCL", "ADR", "INT"])],
       {"ADR": ("sig_in", "Address select, available when the ADR jumper is left completely open: it then sets the I2C address (guide). Leave it alone with the jumper as shipped (0x5C)."),
        "INT": ("sig_out", "Interrupt output. The product page lists data-ready, FIFO flags and a pressure threshold as its sources.")},
       guide=LEARN + "sparkfun-absolute-digital-barometer---lps28dfw-qwiic-hookup-guide", accepts=(1.7, 3.6),
       datasheet=("ST LPS28DFW datasheet (SparkFun copy)", CDN + "a/4/0/b/b/LPS28DFW-Datasheet.pdf", "supply range, I2C address, pressure ranges"),
       extra_sources=[("SparkFun LPS28DFW Qwiic schematic (PDF)", CDN + "a/0/b/5/b/SparkFun_Absolute_Digital_Barometer-LPS28DFW_Qwiic.pdf", "header pins")],
       expect="Expect 0x5C (0x5D if the ADR jumper was moved).",
       chip_text="The LPS28DFW from STMicroelectronics: a piezoresistive pressure sensor under a gel-filled metal lid that keeps water out (guide).")

    # ------------------------------------------------------------ 4/5. SCD40 and SCD41 CO2
    for pid, cid, chip, nm, acc, rng, extra_note in (
            (18365, "sparkfun-scd40-qwiic", "SCD40", "SCD40", "+/-(50 ppm + 5% of reading), best between 400 and 2,000 ppm", "0 to 40,000 ppm CO2 output range",
             "The SCD40 has no single-shot mode: that is a feature of the SCD41 (guide)."),
            (18366, "sparkfun-scd41-qwiic", "SCD41", "SCD41", "+/-(40 ppm + 5% of reading), best between 400 and 5,000 ppm", "0 to 40,000 ppm CO2 output range",
             "The SCD41 also has a single-shot mode for low power, about 0.5 mA at 3.3 V with one reading every five minutes (guide).")):
        bd(pid, cid, f"{nm} CO2 sensor (SparkFun Qwiic)", chip,
           f"A carbon dioxide sensor that measures CO2 by sound: infrared light makes the gas vibrate and a tiny microphone hears it. It also reports temperature and humidity, over I2C.",
           [["CO2 output range", "0-40,000 ppm (guide)"], ["CO2 accuracy", acc + " (guide)"], ["Humidity", "0-100 %RH, +/-9 %RH over the full range (guide)"],
            ["Temperature", "-10 to 60 C, +/-1.5 C over the full range (guide)"], ["Supply", "2.4 to 5.5 V on the sensor; the board runs it at 3.3 V (guide)"],
            ["Current", "205 mA max and 18 mA typical in Normal mode at 3.3 V (guide)"], ["I2C address", "0x62 (guide)"], ["Board", "25.4 x 25.4 mm (Eagle file)"]],
           ["It draws up to 205 mA at 3.3 V for short bursts (guide), so power it from a supply that can deliver that; a weak 3.3 V pin may reset your board.",
            "The sensor accepts 2.4 to 5.5 V (guide) but the pad is labelled 3V3 and the I2C pull-ups go to that same rail: feed it 3.3 V.",
            "The I2C bus takes 1000 ms to start after a reset and supports up to 100 kHz (guide). Wait before the first read.",
            extra_note],
           [("J3", ["GND", "3V3", "SDA", "SCL"])],
           {"3V3": ("power", "3.3 V supply in. The sensor accepts 2.4 to 5.5 V (guide) but the board is built for 3.3 V.", {"accepts": [2.4, 3.6]})},
           guide=RAWGH + EG[pid][0] + "/" + EG[pid][1] + "/docs/hardware_overview.md", accepts=(2.4, 3.6),
           datasheet=("Sensirion SCD4x datasheet (SparkFun copy)", CDN + "d/4/9/a/d/Sensirion_CO2_Sensors_SCD4x_Datasheet.pdf", "supply range, I2C address, accuracy"),
           expect="Expect 0x62.",
           chip_text=f"The {nm} from Sensirion: a photoacoustic CO2 sensor with a built-in humidity and temperature sensor (guide).",
           guide_used_for="SCD4x sensing parameters, I2C address, jumpers (the guide's hardware overview page)")

    # ------------------------------------------------------------ 6. ISM330DHCX
    bd(19764, "sparkfun-ism330dhcx-qwiic", "ISM330DHCX 6DoF IMU (SparkFun Qwiic)", "ISM330DHCX",
       "A six-axis motion sensor (accelerometer plus gyroscope) from ST, built for industrial use, on I2C. It has a machine learning core and can read other sensors through it.",
       [["Accelerometer", "+/-2/4/8/16 g (product page)"], ["Gyroscope", "+/-125 to +/-4000 dps (product page)"], ["Supply", "1.71 to 3.6 V (product page)"],
        ["Temperature range", "-40 to +105 C (product page)"], ["I2C address", "0x6B default, 0x6A alternate (product page)"], ["Board", "25.4 x 25.4 mm (Eagle file)"]],
       ["It is a 1.71 to 3.6 V part. Give it 3.3 V, not 5 V.",
        "To get 0x6A, cut the power side of the address jumper and close the ground side. Opening both jumpers switches the board to SPI (guide).",
        "SCX and PICOX are a second I2C bus the IMU controls for other sensors; you must cut their jumpers to use it (guide). Leave them alone for normal use.",
        "OCS, PICOX and POCIX belong to the auxiliary SPI (modes 3 and 4), which is for things like a camera stabiliser (guide)."],
       [("JP1", ["POCI", "CS", "SCL", "SDA", "3V3", "GND"]), ("JP3", ["INT2", "INT1", "OCS", "SCX", "PICOX", "POCIX"])],
       {"POCI": ("sig_out", "SPI data out of the IMU (peripheral out, controller in). Only used in SPI mode."),
        "CS": ("sig_in", "SPI chip select. Only used in SPI mode; leave it alone for I2C."),
        "SCL": ("sig_in", "I2C clock for the main bus (guide). Also on both Qwiic connectors."),
        "SDA": ("io", "I2C data for the main bus (guide). Also on both Qwiic connectors."),
        "3V3": ("power", "3.3 V supply in. The guide says the supply should range from 1.71 V to 3.6 V.", {"accepts": [1.71, 3.6]}),
        "INT2": ("sig_out", "Second interrupt output. The guide says it can also be configured as an input, used in sensor-hub mode to say data is ready on an attached sensor."),
        "INT1": ("sig_out", "First interrupt output (free-fall, wake-up, orientation, tap and similar events, guide)."),
        "OCS": ("sig_in", "Enable pin for the auxiliary SPI modes 3 and 4 (guide). Leave it alone for normal use."),
        "SCX": ("io", "Clock of the IMU's second I2C bus, used in sensor-hub mode 2 (guide). Its jumper must be cut to use it."),
        "PICOX": ("io", "Data of the second I2C bus (SDX/PICOX, guide), or data in for the auxiliary SPI in mode 4. Its jumper must be cut to use it as I2C."),
        "POCIX": ("sig_out", "Auxiliary SPI data out, used for one-way output in mode 3 and for two-way communication with PICOX in mode 4 (guide).")},
       guide=LEARN + "qwiic-6dof---ism330dhcx-hookup-guide", accepts=(1.71, 3.6), interfaces=("I2C", "SPI"),
       datasheet=("ST ISM330DHCX datasheet (SparkFun copy)", CDN + "d/4/6/d/f/ism330dhcx_Datasheet.pdf", "supply range, interfaces"),
       extra_sources=[("SparkFun ISM330DHCX schematic (PDF)", CDN + "e/8/9/c/3/SparkFun_6DoF_ISM330DHCX_Schematic.pdf", "header pins")],
       expect="Expect 0x6B (0x6A if the address jumpers were changed).",
       chip_text="The ISM330DHCX from STMicroelectronics: a 3D accelerometer and 3D gyroscope system-in-package (guide).",
       note="The header rows follow the pad numbers of the Eagle file (JP1 pads 1 to 6, JP3 pads 1 to 6).")

    # ------------------------------------------------------------ 7. BMI270
    bd(22397, "sparkfun-bmi270-qwiic", "BMI270 6DoF IMU (SparkFun Qwiic)", "BMI270",
       "A low-power six-axis motion sensor from Bosch for wearables, with built-in step counting and gesture detection, on I2C.",
       [["Accelerometer", "16-bit, +/-2/4/8/16 g (product page)"], ["Gyroscope", "16-bit, +/-125 to +/-2000 dps (product page)"], ["Operation", "1.8 V and 3.3 V (product page)"],
        ["I2C address", "0x68 default, 0x69 alternate (product page)"], ["Auxiliary interface", "400 kHz AUX sensor interface (product page)"], ["Board", "25.4 x 25.4 mm (Eagle file)"]],
       ["It is a 3.3 V part at most (datasheet: VDD 1.71 to 3.6 V). Do not give it 5 V.",
        "ASDX, ASCX, OCS and OSDO are the chip's secondary interface (for an external sensor such as a magnetometer, or an OIS controller); leave them alone for normal use.",
        "The Micro board has the same chip but a different shape and no breakout header for most of these pins.",
        "The default address is 0x68; the datasheet's SDO pin (ADR on this board) sets the lowest address bit."],
       [("J3", ["ASDX", "ASCX", "INT1", "INT2", "OCS", "OSDO"]), ("J4", ["GND", "3V3", "SDA", "SCL", "ADR", "CS"])],
       {"ASDX": ("io", "Secondary interface data (ASDx). The datasheet says it is the data line when the IMU controls an external sensor, or an OIS interface pin."),
        "ASCX": ("io", "Secondary interface clock (ASCx), the matching clock line for ASDX (datasheet)."),
        "INT1": ("sig_out", "Interrupt output 1 (datasheet pin INT1)."),
        "INT2": ("sig_out", "Interrupt output 2 (datasheet pin INT2)."),
        "OCS": ("sig_in", "Chip select of the OIS interface (datasheet pin OCSB); a do-not-connect pin when OIS is not used."),
        "OSDO": ("sig_out", "Data out of the OIS interface (datasheet pin OSDO); a do-not-connect pin when OIS is not used."),
        "3V3": ("power", "3.3 V supply in. The chip's VDD range is 1.71 to 3.6 V (datasheet).", {"accepts": [1.71, 3.6]}),
        "ADR": ("sig_in", "Address select: the chip's SDO pin. It sets the I2C address (0x68 default, 0x69, product page)."),
        "CS": ("sig_in", "SPI chip select (CSB). For I2C leave it alone.")},
       guide=RAWGH + EG[22397][0] + "/" + EG[22397][1] + "/docs/hardware_overview.md", accepts=(1.71, 3.6), interfaces=("I2C", "SPI"),
       datasheet=("Bosch BMI270 datasheet (SparkFun copy)", CDN + "5/e/8/a/b/bst-bmi270-ds000-Mar2026.pdf", "pin description, secondary interface, supply range"),
       extra_sources=[("SparkFun BMI270 schematic (PDF)", CDN + "c/a/3/d/f/SparkFun_Qwiic_6DoF_BMI270-Schematic.pdf", "header pins")],
       expect="Expect 0x68 (0x69 if ADR is tied high).",
       chip_text="The BMI270 from Bosch Sensortec: a 16-bit accelerometer and gyroscope with on-chip motion and gesture detection (product page).",
       guide_used_for="BMI270 hardware overview, jumpers (the guide's hardware overview page)")

    # ------------------------------------------------------------ 8/9. KX132 and KX134
    for pid, cid, chip, rng in ((17871, "sparkfun-kx132-qwiic", "KX132", "+/-2, +/-4, +/-8 or +/-16 g"), (17589, "sparkfun-kx134-qwiic", "KX134", "+/-8, +/-16, +/-32 or +/-64 g")):
        bd(pid, cid, f"{chip} accelerometer (SparkFun Qwiic)", chip,
           f"A three-axis accelerometer from Kionix that samples up to 25,600 times a second, on I2C or SPI. The {chip} measures {rng}.",
           [["Measurement range", rng + ", user selectable (product page)"], ["Output data rate", "up to 25600 Hz (product page)"],
            ["Supply", "1.7 to 3.6 V on VDD (datasheet table)"], ["I2C address", "0x1E default, 0x1F alternate (product page)"],
            ["Bus speed", "I2C up to 3.4 MHz and SPI up to 10 MHz (product page)"], ["Board", "25.4 x 25.4 mm (Eagle file)"]],
           ["It is a 3.3 V part (VDD 1.7 to 3.6 V in the datasheet). Do not give it 5 V.",
            "TRIG is the FIFO trigger input. The datasheet says to connect it to GND when you do not use the external trigger option.",
            "SPI is only on the 0.1 inch header (SDI, SDO, SCL, CS); the Qwiic connectors carry I2C only (product page).",
            f"The KX132 and KX134 boards share one PCB: only the chip and its measurement ranges differ. This part is the {chip} board."],
           [("J5", ["GND", "3V3", "SDI@SDA", "SCL", "SDO", "CS"]), ("J1", ["TRIG", "INT1", "INT2"])],
           {"3V3": ("power", "3.3 V supply in. The datasheet gives VDD 1.7 to 3.6 V.", {"accepts": [1.7, 3.6]}),
            "SDI": ("io", "I2C data (SDA), also SPI data in (SDI/SDA on the chip, datasheet). Also on both Qwiic connectors."),
            "SCL": ("sig_in", "I2C clock, also the SPI clock (SCLK/SCL on the chip). Also on both Qwiic connectors."),
            "SDO": ("io", "SPI data out. In I2C mode it is the address select (SDO/ADDR on the chip: it sets the lowest address bit, datasheet). Leave it alone for the default 0x1E."),
            "CS": ("sig_in", "SPI chip select (nCS on the chip). Leave it alone for I2C."),
            "TRIG": ("sig_in", "FIFO trigger input (datasheet: connect it to GND when you do not use the external trigger option)."),
            "INT1": ("sig_out", "Physical interrupt 1 (push-pull on the chip, datasheet). Free-fall, tap, wake-up and data-ready events can drive it."),
            "INT2": ("sig_out", "Physical interrupt 2 (datasheet pin INT2).")},
           guide=LEARN + "triple-axis-accelerometer-breakout---kx13x-qwiic-hookup-guide-", accepts=(1.7, 3.6), interfaces=("I2C", "SPI"),
           datasheet=("Kionix KX134-1211 datasheet (SparkFun copy; the KX132 datasheet has the same pin table)", CDN + "4/2/3/2/f/kx134-1211-e_SEN-17589.pdf",
                      "pin description (SDI/SDA, SDO/ADDR, nCS, TRIG, INT1, INT2), supply range, I2C addresses 0x1E and 0x1F"),
           extra_sources=[("SparkFun KX13X schematic (PDF)", CDN + "f/0/9/c/1/Qwiic_KX13X-Schematic.pdf", "header pins")],
           expect="Expect 0x1E (0x1F if the address was changed).",
           chip_text=f"The Kionix {chip}: a tri-axis digital accelerometer with a 512-byte FIFO (product page).",
           note="Both the KX132 and the KX134 board use the same Eagle file (Qwiic_KX13X.brd).")

    # ------------------------------------------------------------ 10. VL53L4CD
    bd(18993, "sparkfun-vl53l4cd-qwiic", "VL53L4CD distance sensor (SparkFun Qwiic)", "VL53L4CD",
       "A time-of-flight distance sensor from ST: it times a pulse of invisible laser light to measure distances from 1 mm to 1.3 m, over I2C.",
       [["Range", "1 mm to 1300 mm, +/-1 mm resolution (product page)"], ["Light source", "Class 1 940 nm VCSEL, 18 degree field of view (product page)"],
        ["Max read rate", "100 Hz (product page)"], ["Supply", "2.6 V to 3.5 V (product page)"], ["I2C address", "0x29, hardware defined (product page)"],
        ["Board", "25.4 x 25.4 mm (Eagle file)"]],
       ["The address 0x29 is fixed in hardware. A second VL53L4CD on the same bus needs an I2C multiplexer (product page).",
        "It is a 3.3 V part (2.6 V to 3.5 V on the product page). Do not give it 5 V.",
        "Bright sunlight and shiny or very dark targets change the reading; the sensor measures light that bounces off the target.",
        "INT is open drain, so it needs a pull-up if your input does not have one (datasheet)."],
       [("J7", ["GND", "3V3", "SDA", "SCL", "INT", "SHUT"])],
       {"3V3": ("power", "3.3 V supply in. The product page gives 2.6 V to 3.5 V.", {"accepts": [2.6, 3.5]}),
        "INT": ("sig_out", "Interrupt output (the chip's GPIO1). The datasheet calls it an open drain output.", {"drives_v": 0}),
        "SHUT": ("sig_in", "Shutdown input (the chip's XSHUT), active low: pulling it low switches the sensor off (datasheet). Leave it alone or high for normal use.")},
       guide=LEARN + "qwiic-distance-sensor-vl53l1x-vl53l4cd-hookup-guide", accepts=(2.6, 3.5),
       datasheet=("ST VL53L4CD datasheet (SparkFun copy)", CDN + "d/b/b/7/c/vl53l4cd.pdf", "pin description: XSHUT active low, GPIO1 open-drain interrupt"),
       extra_sources=[("SparkFun VL53L4CD Qwiic schematic (PDF)", CDN + "9/4/2/b/a/SparkFun_Qwiic_Distance_Sensor_VL53L4CD_Schematic.pdf", "header pins")],
       expect="Expect 0x29.",
       chip_text="The VL53L4CD from STMicroelectronics: a laser time-of-flight ranging sensor with a built-in 940 nm emitter (product page).")


if __name__ == "__main__":
    run()
