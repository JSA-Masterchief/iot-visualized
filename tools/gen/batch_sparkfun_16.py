"""Batch: SparkFun breakout boards, part 9 (sparkfun4 group, third run, round 15): ADXL345, MPU-6050, MPL3115A2, APDS-9960, ISL29125,
MS5803-14BA, LSM9DS1, ADXL362, LTC3588 energy harvester, opto-isolator, Qwiic Button (red and green LED).

    python batch_sparkfun_16.py <folder with <product id>.brd files>

Same method as batch_sparkfun_7.py. Geometry and header labels come from SparkFun's Eagle .brd files at the commit pinned in EG
(github.com/sparkfun/<repo>/Hardware). Where a pad has no readable label in the .brd, the name comes from the Eagle schematic nets
(same commit) and is written with '='. Sketches use no library (only Wire / SPI), so there is no Library Manager name to get wrong.
"""
from batch_sparkfun_7 import bd, gh, EG, LEARN, CDN, RAWGH, Q33  # noqa: F401
from common import UNO

EG.update({
    9836: ("ADXL345_Breakout", "8e83a624bcaea0a3071885c58634b56fbefa346d", "Hardware/ADXL345_Breakout.brd"),
    11028: ("MPU-6050_Breakout", "969bc827e21e1dafac3bdbef77d19107fbd93bcf", "Hardware/Triple_Axis_Accelerometer_-_Gyro_Breakout_-_MPU-6050.brd"),
    11084: ("MPL3115A2_Breakout", "d80362a56081f9dc7d808d2cca5a535589d9becb", "hardware/MPL3115A2_breakout.brd"),
    12787: ("APDS-9960_RGB_and_Gesture_Sensor", "a7f08275b6e7ac03d1b88dd20fd5c58063f0e6b7", "Hardware/SparkFun_APDS-9960_RGB_and_Gesture_Sensor.brd"),
    12829: ("ISL29125_Breakout", "97a4a9128a247f3f6526d20b2deab9c502e6d48e", "Hardware/SparkFun_ISL29125_Breakout.brd"),
    12909: ("MS5803-14BA_Breakout", "06fa9f23e3c6b21b5588d30fa55342043b2a4e08", "Hardware/SparkFun_MS5803-14BA_Breakout.brd"),
    15932: ("Qwiic_Button", "e89a82fe2ddb293bfe0d6d9f63ccf4782a77c359", "Hardware/Qwiic_Button.brd"),
    16842: ("Qwiic_Button", "e89a82fe2ddb293bfe0d6d9f63ccf4782a77c359", "Hardware/Qwiic_Button.brd"),
    13284: ("LSM9DS1_Breakout", "3ee0de320d57b116cb784dbdd477e11ae75f9b32", "Hardware/SparkFun-LSM9DS1-Breakout.brd"),
    11446: ("ADXL362_Breakout", "59a85587537e4fc45d4ad3c78782bf165ba9caac", "Hardware/ADXL362_BOB.brd"),
    9946: ("Energy_Harvester_Breakout-LTC3588", "bc2d0ff7491171c5d922b5caa85ce6d91347c837", "Hardware/SparkFun_Energy_Harvester_Breakout-LTC3588.brd"),
    9118: ("Opto_Isolator_Breakout", "fcf3b555d61089760e7e3c924f89e31108b939b3", "Hardware/SparkFun_Opto_Isolator_Breakout.brd"),
})

ADXL362_SKETCH = """
// SparkFun ADXL362: read the device ID over SPI, no library.
// Wiring: V+ -> 3V3, GND -> GND. The ADXL362 is a 3.3 V part and an Uno's SPI pins are 5 V: on an Uno put a level shifter on
// !CS (D10), MOSI (D11) and SCK (D13) and take MISO (D12) from the board directly. A 3.3 V board needs no shifter.
// Reading register 0x00 (DEVID_AD) must give 0xAD (datasheet register map).

#include <SPI.h>

const int CS = 10;

void setup() {
  Serial.begin(9600);
  pinMode(CS, OUTPUT);
  digitalWrite(CS, HIGH);
  SPI.begin();
}

void loop() {
  SPI.beginTransaction(SPISettings(1000000, MSBFIRST, SPI_MODE0));
  digitalWrite(CS, LOW);
  SPI.transfer(0x0B);             // read register command
  SPI.transfer(0x00);             // register address: DEVID_AD
  byte id = SPI.transfer(0x00);
  digitalWrite(CS, HIGH);
  SPI.endTransaction();
  Serial.print("DEVID_AD = 0x");
  Serial.println(id, HEX);
  delay(1000);
}
"""

LTC_SKETCH = """
// SparkFun Energy Harvester (LTC3588): watch the power-good output, no library.
// Wiring: VIN -> 5V, GND -> GND, EN (the chip's PGOOD output) -> D2. In a real harvester VIN comes from a solar cell or a rectified
// source and the Arduino is powered from the VCC pin; here the Uno is only used to read the signal.
// PGOOD is high when the 3.3 V output is above 92% of its target (datasheet), referenced to the output rail.

const int PGOOD = 2;

void setup() {
  Serial.begin(9600);
  pinMode(PGOOD, INPUT);
}

void loop() {
  Serial.println(digitalRead(PGOOD) ? "output in regulation" : "output not ready");
  delay(500);
}
"""

OPTO_SKETCH = """
// SparkFun Opto-isolator breakout: switch the isolated side on and off from a pin, no library.
// Wiring: IN1 -> D8, GND (input side) -> GND. Leave the high-voltage side (HV, HVG, OUT1, OUT2) to your own supply and load.
// The transistors on the board undo the optocoupler's inversion, so HIGH on IN1 gives a high OUT1 (product page).

const int IN1 = 8;

void setup() {
  pinMode(IN1, OUTPUT);
}

void loop() {
  digitalWrite(IN1, HIGH);
  delay(1000);
  digitalWrite(IN1, LOW);
  delay(1000);
}
"""

I2C_PU = "The I2C lines are pulled up on the board, so a 5 V Arduino's SDA and SCL would put 5 V on a 3.3 V part: use a level shifter, or a 3.3 V board."


def run():
    # ------------------------------------------------------------ 1. ADXL345
    bd(9836, "sparkfun-adxl345-breakout", "ADXL345 accelerometer breakout (SparkFun)", "ADXL345",
       "A small three-axis accelerometer from Analog Devices that reads tilt and motion over I2C or SPI, with tap, free-fall and activity detection.",
       [["Supply", "2.0 to 3.6 V on the board (product page; datasheet VS 2.0 V to 3.6 V)"], ["Resolution", "13-bit, up to +/-16 g, 4 mg/LSB (product page)"],
        ["Current", "40 uA in measurement mode, 0.1 uA in standby at 2.5 V (product page)"], ["Interfaces", "I2C and SPI (3- or 4-wire) (product page)"],
        ["I2C address", "0x1D with SDO high, 0x53 with SDO low (datasheet)"], ["Board", "20.32 x 15.24 mm (Eagle file)"]],
       ["It is a 3.3 V part (2.0 to 3.6 V). Give it 3.3 V, and do not put 5 V on its signal pins: " + I2C_PU,
        "Tie CS high for I2C. The datasheet says there is no default mode if CS is left unconnected, so always tie it high or drive it (guide).",
        "SDO is the I2C address select: high gives 0x1D, low gives 0x53 (datasheet). Do not leave it floating.",
        "When using 3-wire SPI, pull SDO to VDD I/O or ground through 10 kOhm (guide)."],
       [("JP1", ["GND", "VCC", "CS", "INT1", "INT2", "SDO", "SDA", "SCL"])],
       {"VCC": ("power", "Supply in. 2.0 to 3.6 V (product page).", {"accepts": [2.0, 3.6]}),
        "CS": ("sig_in", "Chip select. Tie it high for I2C; in SPI mode the bus master drives it (guide)."),
        "INT1": ("sig_out", "Interrupt 1 output (guide); tap, activity, free-fall and data-ready events can be mapped to it."),
        "INT2": ("sig_out", "Interrupt 2 output (guide)."),
        "SDO": ("io", "SPI data out in 4-wire SPI; in I2C mode it is the alternate address select: high 0x1D, low 0x53 (datasheet)."),
        "SDA": ("io", "I2C data, also SPI data in (SDA/SDI/SDIO, guide)."),
        "SCL": ("sig_in", "I2C clock, also the SPI clock (SCL/SCLK, guide).")},
       guide=LEARN + "adxl345-hookup-guide", accepts=(2.0, 3.6), interfaces=("I2C", "SPI"),
       datasheet=("Analog Devices ADXL345 datasheet (SparkFun copy)", "https://www.sparkfun.com/datasheets/Sensors/Accelerometer/ADXL345.pdf",
                  "pin function table, I2C mode needs CS high, addresses 0x1D and 0x53"),
       extra_sources=[("SparkFun ADXL345 breakout schematic (PDF)", "http://cdn.sparkfun.com/datasheets/Sensors/Accelerometers/ADXL345_Breakout.pdf", "header pins")],
       wiring=[dict(pin="VCC", to=f"{UNO}:3V3"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="SDA", to=f"{UNO}:SDA"), dict(pin="SCL", to=f"{UNO}:SCL"),
               dict(pin="CS", to=f"{UNO}:3V3", tie=True)],
       expect="Expect 0x1D (SDO high) or 0x53 (SDO low). CS must be tied to 3V3 for I2C.",
       chip_text="The ADXL345 from Analog Devices: a 3-axis digital accelerometer with a 32-level FIFO (product page).")

    # ------------------------------------------------------------ 2. MPU-6050
    bd(11028, "sparkfun-mpu6050-breakout", "MPU-6050 accelerometer and gyro breakout (SparkFun)", "MPU-6050",
       "A six-axis motion sensor (accelerometer plus gyroscope) with an on-chip motion processor, on I2C, with the auxiliary I2C bus broken out for a magnetometer.",
       [["Input voltage", "2.3 to 3.4 V (product page); chip VDD 2.375 V to 3.46 V (datasheet)"], ["Gyro ranges", "+/-250, +/-500, +/-1000 and +/-2000 dps (product page)"],
        ["Accelerometer ranges", "+/-2, +/-4, +/-8 and +/-16 g (product page)"], ["I2C address", "AD0 = 0 gives 1101000 (0x68), AD0 = 1 gives 1101001 (0x69) (datasheet)"],
        ["Board", "25.4 x 15.24 mm (Eagle file)"]],
       ["It is a 3.3 V part (2.3 to 3.4 V on the product page). Do not give it 5 V.",
        "VIO is the chip's VLOGIC pin, the I2C logic reference. The datasheet gives VLOGIC as 1.8 V +/-5% or VDD. The CLK, FSYNC and AD0 pads have solder jumpers on the board (product page).",
        "CLK is the chip's CLKIN pin: connect it to GND if unused (datasheet).",
        "ASDA and ASCL are the auxiliary I2C master bus, for an external magnetometer. Leave them alone for normal use.",
        I2C_PU],
       [("JP6", ["ASDA", "ASCL", "CLK@CLKIN", "VIO", "SDA", "SCL", "FSYNC", "INT", "GND", "VDD@VCC"])],
       {"ASDA": ("io", "Auxiliary I2C master data (AUX_DA, datasheet): for an external magnetometer or other sensor."),
        "ASCL": ("io", "Auxiliary I2C master clock (AUX_CL, datasheet)."),
        "CLK": ("sig_in", "Optional external clock input (CLKIN, datasheet). The datasheet says to connect it to GND when unused; the board has a CLK solder jumper for this (product page)."),
        "VIO": ("power", "Logic reference voltage (VLOGIC, datasheet): 1.8 V +/-5% or VDD. The board's VIO jumper ties it to the supply (product page).", {"accepts": [1.71, 3.46]}),
        "FSYNC": ("sig_in", "Frame-synchronisation input (datasheet): an external signal for video, image or GPS sync. Leave it grounded if unused."),
        "INT": ("sig_out", "Interrupt output (datasheet pin INT)."),
        "VDD": ("power", "Supply in (VDD, datasheet): 2.375 V to 3.46 V.", {"accepts": [2.375, 3.46]})},
       guide=None, accepts=(2.375, 3.46),
       datasheet=("InvenSense MPU-6000 / MPU-6050 product specification (mirror)", "https://alliance.seas.upenn.edu/~medesign/wiki/uploads/Guides/MPU6050_datasheet.pdf",
                  "pin descriptions, VDD range, VLOGIC, I2C address from AD0"),
       extra_sources=[("SparkFun MPU-6050 breakout schematic (PDF)", "https://cdn.sparkfun.com/datasheets/Sensors/IMU/Triple_Axis_Accelerometer-Gyro_Breakout_-_MPU-6050_v12.pdf", "header pins")],
       expect="Expect 0x68 (0x69 if AD0 is high).",
       chip_text="The MPU-6050 from InvenSense: a 6-axis motion tracking device with a digital motion processor (product page).",
       note="The AD0 pin is a solder jumper on the board and is not on the header.")

    # ------------------------------------------------------------ 3. MPL3115A2
    bd(11084, "sparkfun-mpl3115a2-breakout", "MPL3115A2 altitude and pressure breakout (SparkFun)", "MPL3115A2",
       "A barometric pressure sensor that reports pressure and altitude to within about 30 cm, plus temperature, over I2C.",
       [["Supply", "1.95 V to 3.6 V (product page)"], ["Digital interface supply", "1.6 V to 3.6 V (product page)"], ["Altitude resolution", "down to 30 cm (product page)"],
        ["Pressure accuracy", "typical +/-0.05 kPa (guide)"], ["I2C address", "0x60 (datasheet)"], ["Bus speed", "up to 400 kHz (product page)"], ["Board", "15.24 x 17.78 mm (Eagle file)"]],
       ["It is a 3.3 V sensor. The guide says to use inline logic level converters or 330 ohm resistors to limit 5 V signals.",
        "Only one MPL3115A2 can live on an I2C bus: its address 0x60 is fixed (guide, datasheet).",
        "It uses the I2C repeated start condition (guide). The Arduino Wire library supports this.",
        "The interrupt outputs can be set to open drain active low (datasheet register 0x28)."],
       [("JP4", ["INT2", "INT1", "SDA", "SCL", "VCC", "GND"])],
       {"INT2": ("sig_out", "Interrupt 2 output (datasheet pin INT2); push-pull or open-drain is chosen in software."),
        "INT1": ("sig_out", "Interrupt 1 output (datasheet pin INT1)."),
        "VCC": ("power", "Supply in: 1.95 V to 3.6 V (product page).", {"accepts": [1.95, 3.6]})},
       guide=LEARN + "mpl3115a2-pressure-sensor-hookup-guide", accepts=(1.95, 3.6),
       datasheet=("NXP (Freescale) MPL3115A2 datasheet (SparkFun copy)", CDN.replace("assets/", "") + "datasheets/Sensors/Pressure/MPL3115A2.pdf",
                  "pin descriptions, supply ranges, slave address 0x60"),
       extra_sources=[("SparkFun MPL3115A2 breakout schematic (PDF)", CDN.replace("assets/", "") + "datasheets/Sensors/Pressure/MPL3115A2_breakout.pdf", "header pins")],
       expect="Expect 0x60.",
       chip_text="The MPL3115A2 from Freescale (now NXP): a MEMS pressure sensor with a 24-bit ADC (product page).")

    # ------------------------------------------------------------ 4. APDS-9960
    bd(12787, "sparkfun-apds9960-breakout", "APDS-9960 RGB and gesture sensor breakout (SparkFun)", "APDS-9960",
       "A light, colour, proximity and gesture sensor: wave a hand over it and it tells you which way the hand moved, over I2C.",
       [["Supply (VCC)", "2.4 to 3.6 V (guide, datasheet)"], ["IR LED supply (VL)", "3.0 to 4.5 V when its jumper is open (guide)"],
        ["Detection range", "4 to 8 in (10 to 20 cm) (product page)"], ["I2C address", "0x39 (product page)"], ["Board", "15.24 x 20.32 mm (Eagle file)"]],
       ["It is a 3.3 V part. The guide says you must use 3.3 V: 5 V power or 5 V I2C can damage it, so a 5 V Arduino needs a level shifter.",
        "VL is only used when the PS jumper is opened; with it closed (as shipped) the IR LED is powered from VCC and VL stays unconnected (guide).",
        "The I2C pull-ups are on the board through a 3-way jumper, closed by default (guide).",
        "INT is active low, and the chip's interrupt pin is open drain (datasheet)."],
       [("JP1", ["VL", "GND", "VCC", "SDA", "SCL", "INT"])],
       {"VL": ("power", "Optional power for the IR LED if the PS jumper is opened: 3.0 to 4.5 V (guide).", {"accepts": [3.0, 4.5]}),
        "VCC": ("power", "Powers the APDS-9960: 2.4 to 3.6 V (guide).", {"accepts": [2.4, 3.6]}),
        "INT": ("sig_out", "Interrupt output, active low, open drain (guide, datasheet).", {"drives_v": 0})},
       guide=LEARN + "apds-9960-rgb-and-gesture-sensor-hookup-guide", accepts=(2.4, 3.6),
       datasheet=("Avago APDS-9960 datasheet (SparkFun copy)", "https://cdn.sparkfun.com/datasheets/Sensors/Proximity/apds9960.pdf", "pins, supply range, open-drain INT"),
       extra_sources=[("SparkFun APDS-9960 breakout schematic (PDF)", "https://cdn.sparkfun.com/datasheets/Sensors/Proximity/SparkFun_APDS-9960_RGB_and_Gesture_Sensor-v10.pdf", "header pins")],
       expect="Expect 0x39.",
       chip_text="The APDS-9960 from Avago: ambient light, RGB colour, proximity and gesture sensing in one module (product page).")

    # ------------------------------------------------------------ 5. ISL29125
    bd(12829, "sparkfun-isl29125-breakout", "ISL29125 RGB light sensor breakout (SparkFun)", "ISL29125",
       "A colour sensor that reads how much red, green and blue light there is, while rejecting infrared, over I2C.",
       [["Supply", "2.25 to 3.63 V on the chip (datasheet); the board runs it at 3.3 V (product page)"], ["I2C supply", "1.7 V to 3.63 V (datasheet)"],
        ["Current", "56 uA operating (product page)"], ["ADC resolution", "16 bits (product page)"], ["Board", "17.78 x 16.51 mm (Eagle file)"]],
       ["It is a 3.3 V part. The product page says to use a logic level converter with a 5 V microcontroller.",
        "INT is open drain and active low; it stays low until the interrupt status bit is reset (datasheet).",
        "The chip has one fixed I2C address, so two of them need a multiplexer."],
       [("JP1", ["GND", "3.3V@3V3", "SDA", "SCL", "!INT@INT"])],
       {"3.3V": ("power", "3.3 V supply in. The chip accepts 2.25 to 3.63 V (datasheet).", {"accepts": [2.25, 3.63]}),
        "!INT": ("sig_out", "Interrupt output, active low, open drain (datasheet).", {"drives_v": 0})},
       guide=LEARN + "isl29125-rgb-light-sensor-hookup-guide", accepts=(2.25, 3.63),
       datasheet=("Intersil ISL29125 datasheet (SparkFun copy)", "https://cdn.sparkfun.com/datasheets/Sensors/LightImaging/isl29125.pdf", "supply range, INT open drain"),
       extra_sources=[("SparkFun ISL29125 breakout schematic (PDF)", "https://cdn.sparkfun.com/datasheets/Sensors/LightImaging/ISL29125%20Breakout-v10.pdf", "header pins")],
       expect="It prints the address the sensor answers on.",
       chip_text="The ISL29125 from Intersil: an RGB colour light sensor in a 6-lead ODFN package (datasheet).")

    # ------------------------------------------------------------ 6. MS5803-14BA
    bd(12909, "sparkfun-ms5803-14ba-breakout", "MS5803-14BA pressure sensor breakout (SparkFun)", "MS5803",
       "A gel-protected pressure sensor that reads up to 14 bar, so it can measure water depth as well as air pressure, over I2C or SPI.",
       [["Supply", "1.8 to 3.6 V (product page, datasheet)"], ["Pressure range", "0 to 14 bar (product page)"], ["Resolution", "1 / 0.6 / 0.4 / 0.3 / 0.2 mbar (product page)"],
        ["Peak supply current", "1.4 mA (product page)"], ["Board", "20.32 x 17.78 mm (Eagle file)"]],
       ["It is a 3.3 V part. The guide says to connect 3.3 V and GND only to a 3.3 V supply: larger voltages permanently damage it.",
        "To switch from I2C to SPI you must change solder jumpers on the board: the Arduino library only supports I2C (guide).",
        "PS high selects I2C and low selects SPI (datasheet); SDO and AD/CS are the SPI data out and the chip select / address pin.",
        "The gel membrane protects the sensor against water, but the board itself is not waterproof."],
       [("JP1", ["GND", "3.3v@3V3", "=SDA/SDI@SDA", "=SCL/SCLK@SCL", "SDO", "=AD/CS@CS", "PS"])],
       {"3.3v": ("power", "3.3 V supply in: 1.8 to 3.6 V (product page, datasheet).", {"accepts": [1.8, 3.6]}),
        "SDA/SDI": ("io", "I2C data, also the SPI data in (SDA/SDI, schematic)."),
        "SCL/SCLK": ("sig_in", "I2C clock, also the SPI clock (SCL/SCLK, schematic)."),
        "SDO": ("sig_out", "SPI data out (datasheet)."),
        "AD/CS": ("sig_in", "SPI chip select; in I2C mode it is the address select pin (AD/CS, schematic; CSB in the datasheet)."),
        "PS": ("sig_in", "Protocol select: high gives I2C, low gives SPI (datasheet). The board's jumpers set it.")},
       guide=LEARN + "ms5803-14ba-pressure-sensor-hookup-guide", accepts=(1.8, 3.6), interfaces=("I2C", "SPI"),
       datasheet=("Measurement Specialties MS5803-14BA datasheet (SparkFun copy)", "https://cdn.sparkfun.com/datasheets/Sensors/Weather/ms5803_14ba.pdf", "protocol select, supply range"),
       extra_sources=[("SparkFun MS5803-14BA breakout schematic (PDF)", "https://cdn.sparkfun.com/datasheets/Sensors/Weather/MS5803-14BA_Breakout_v10.pdf", "header pins")],
       expect="It prints the address the sensor answers on.",
       chip_text="The MS5803-14BA from Measurement Specialties: a 24-bit digital pressure sensor in a gel-filled stainless steel cap (product page).")

    # ------------------------------------------------------------ 7. LSM9DS1
    bd(13284, "sparkfun-lsm9ds1-breakout", "LSM9DS1 9DoF IMU breakout (SparkFun)", "LSM9DS1",
       "A nine-axis motion sensor: accelerometer, gyroscope and magnetometer in one ST chip, over I2C or SPI.",
       [["Accelerometer", "+/-2, 4, 8 or 16 g (product page)"], ["Gyroscope", "+/-245, 500 and 2000 dps (product page)"], ["Magnetometer", "+/-4, 8, 12 or 16 gauss (product page)"],
        ["Supply", "2.4 V to 3.6 V on the board (guide); chip analog supply 1.9 V to 3.6 V (datasheet)"], ["Board", "22.86 x 22.86 mm (Eagle file)"]],
       ["It is a 3.3 V device. The guide says voltages above about 3.6 V can permanently damage it; a 5 V Arduino needs a level shifter for SPI, and the I2C pull-ups go to VDD.",
        "Three solder jumpers on the back come closed and pull CS_AG, CS_M, SDO_AG and SDO_M up, which puts the chip in I2C mode (guide). Open them for SPI.",
        "It is two sensors in one package: the accelerometer and gyro and the magnetometer have their own chip-select, address-select and interrupt pins.",
        "DEN is the gyroscope data-enable pin, and the guide says the datasheet says little about it."],
       [("JP1", ["GND", "VDD", "SDA", "SCL"]),
        ("JP2", ["=SDO_A/G@SDO_AG", "=SDO_M@SDO_M", "=CS_A/G@CS_AG", "=CS_M@CS_M", "=DRDY_M@RDY", "=INT_M@INTM", "=INT1_A/G@INT1", "=INT2_A/G@INT2", "=DEN_A/G@DEN"])],
       {"VDD": ("power", "Supply in, not regulated on the board: 2.4 V to 3.6 V (guide).", {"accepts": [2.4, 3.6]}),
        "SDA": ("io", "I2C data, or SPI MOSI (guide)."),
        "SCL": ("sig_in", "I2C and SPI serial clock (guide)."),
        "SDO_A/G": ("io", "SPI: accelerometer and gyro MISO. I2C: sets the lowest address bit of the accel/gyro (SA0_AG, guide)."),
        "SDO_M": ("io", "SPI: magnetometer MISO. I2C: sets the lowest address bit of the magnetometer (SA0_M, guide)."),
        "CS_A/G": ("sig_in", "Accel/gyro chip select. Keep it high for I2C, drive it low to select SPI (guide)."),
        "CS_M": ("sig_in", "Magnetometer chip select. Keep it high for I2C, drive it low to select SPI (guide)."),
        "DRDY_M": ("sig_out", "Magnetometer data ready (DRDY_M): new data is available. Not programmable (guide)."),
        "INT_M": ("sig_out", "Magnetometer interrupt, programmable on a threshold (guide)."),
        "INT1_A/G": ("sig_out", "Accel/gyro interrupt 1, programmable (guide)."),
        "INT2_A/G": ("sig_out", "Accel/gyro interrupt 2, programmable (guide)."),
        "DEN_A/G": ("sig_in", "Gyroscope data enable (guide).")},
       guide=LEARN + "lsm9ds1-breakout-hookup-guide", accepts=(2.4, 3.6), interfaces=("I2C", "SPI"),
       datasheet=("ST LSM9DS1 datasheet (SparkFun copy)", CDN + "learn_tutorials/3/7/3/LSM9DS1_Datasheet.pdf", "supply range, pin description"),
       extra_sources=[("SparkFun LSM9DS1 breakout schematic (PDF)", "https://cdn.sparkfun.com/datasheets/Sensors/IMU/SparkFun-LSM9DS1-Breakout_v10.pdf", "header pins and jumpers")],
       expect="It prints the two addresses (accel/gyro and magnetometer) the board answers on.",
       chip_text="The LSM9DS1 from STMicroelectronics: a system-in-package with a 3D accelerometer, 3D gyroscope and 3D magnetometer (guide).",
       note="The pad names of the second header follow the Eagle schematic nets.")

    # ------------------------------------------------------------ 8. ADXL362
    bd(11446, "sparkfun-adxl362-breakout", "ADXL362 accelerometer breakout (SparkFun)", "ADXL362",
       "An ultra-low-power three-axis accelerometer from Analog Devices that you talk to over SPI, with wake-on-motion for battery projects.",
       [["Supply and I/O voltage", "1.6 V to 3.5 V (product page, datasheet)"], ["Measurement ranges", "+/-2, +/-4 or +/-8 g (product page)"], ["Resolution", "1 mg/LSB (product page)"],
        ["Noise", "down to 175 ug/sqrt(Hz) (product page)"], ["Interface", "SPI only (product page)"], ["Board", "12.7 x 10.16 mm (Eagle file)"]],
       ["It is a 3.3 V part and SPI only: it has no I2C.",
        "The board has no level shifting: the Uno's 5 V SPI pins need a level shifter, so this part is wired to the Uno for power only.",
        "The device ID register 0x00 reads 0xAD (datasheet register map): a quick check that the wiring works.",
        "INT1 and INT2 are interrupt outputs, used for wake-on-motion (product page)."],
       [("JP1", ["!CS@CS", "MISO", "MOSI", "SCK"]), ("JP2", ["V+@VPLUS", "GND", "INT1", "INT2"])],
       {"!CS": ("sig_in", "SPI chip select, active low (datasheet !CS)."),
        "MISO": ("sig_out", "SPI data out of the accelerometer."),
        "MOSI": ("sig_in", "SPI data in to the accelerometer."),
        "SCK": ("sig_in", "SPI clock."),
        "V+": ("power", "Supply in: 1.6 V to 3.5 V (product page, datasheet).", {"accepts": [1.6, 3.5]}),
        "INT1": ("sig_out", "Interrupt output 1 (datasheet)."),
        "INT2": ("sig_out", "Interrupt output 2 (datasheet).")},
       guide=None, accepts=(1.6, 3.5), interfaces=("SPI",),
       datasheet=("Analog Devices ADXL362 datasheet (SparkFun copy)", "http://cdn.sparkfun.com/datasheets/BreakoutBoards/ADXL362.pdf", "supply range, register map DEVID_AD = 0xAD"),
       extra_sources=[("SparkFun ADXL362 breakout schematic (PDF)", "https://cdn.sparkfun.com/datasheets/BreakoutBoards/ADXL362%20BOB%20v01.pdf", "header pins")],
       wiring=[dict(pin="VPLUS", to=f"{UNO}:3V3"), dict(pin="GND", to=f"{UNO}:GND_1")],
       sketch=ADXL362_SKETCH, sketch_name="read_device_id", code_title="Read the device ID over SPI",
       chip_text="The ADXL362 from Analog Devices: a 3-axis MEMS accelerometer with very low power consumption (product page).")

    # ------------------------------------------------------------ 9. LTC3588 energy harvester
    bd(9946, "sparkfun-energy-harvester-ltc3588", "Energy harvester breakout LTC3588 (SparkFun)", "LTC3588",
       "A nanopower energy-harvesting power supply: it collects charge from a piezo element or a solar cell and delivers a steady 3.3 V (by default) for a small low-power load.",
       [["Input operating range", "2.7 V to 20 V (datasheet)"], ["Output voltages", "1.8, 2.5, 3.3 or 3.6 V, selectable (product page)"], ["Output current", "up to 100 mA continuous (product page)"],
        ["Quiescent current", "950 nA in regulation, 450 nA in UVLO (datasheet)"], ["Input clamp", "20 V (product page)"], ["Board", "20.32 x 12.7 mm (Eagle file)"]],
       ["The board comes set to 3.3 V output (product page). D0 and D1 are set by two solder jumpers; D0 and D1 must each be tied high to VIN2 or low to GND (datasheet).",
        "The input is clamped to 20 V by a shunt, up to 25 mA, so a source that can supply more current will overheat it (datasheet).",
        "The VCC pin is the regulated output (the chip's VOUT), not an input. EN on the silkscreen is the chip's PGOOD output, high when the output is above 92% of its target (datasheet).",
        "For a piezo element use PZ1 and PZ2 (they feed a full-wave bridge); for a DC or solar source use VIN (product page)."],
       [("JP2", ["VCC", "EN", "D1", "D0", "GND"]), ("JP4", ["VIN", "PZ2", "PZ1", "GND@GND_B", "GND@GND_C"])],
       {"VCC": ("power", "Regulated output (VOUT): 3.3 V as shipped, selectable to 1.8, 2.5 or 3.6 V (product page). Up to 100 mA.", {"volts": 3.3}),
        "EN": ("sig_out", "Silkscreen EN; schematic net to the chip's PGOOD: high when VOUT is above 92% of target, referenced to the VOUT rail (datasheet)."),
        "D1": ("sig_in", "Output voltage select bit D1 (datasheet): tie high to VIN2 or low to GND. Normally set by the solder jumper."),
        "D0": ("sig_in", "Output voltage select bit D0 (datasheet): tie high to VIN2 or low to GND. Normally set by the solder jumper."),
        "VIN": ("power", "Rectified input voltage (VIN): 2.7 V to 20 V operating (datasheet), clamped to 20 V.", {"accepts": [2.7, 20]}),
        "PZ2": ("lead", "Piezo or other AC source input 2 (PZ2, datasheet); used together with PZ1."),
        "PZ1": ("lead", "Piezo or other AC source input 1 (PZ1, datasheet); used together with PZ2.")},
       guide=None, accepts=(2.7, 20), category="power", interfaces=("DC power",), logic_v=3.3, drives=3.3,
       datasheet=("Linear Technology LTC3588-1 datasheet (SparkFun copy)", "https://cdn.sparkfun.com/datasheets/BreakoutBoards/35881fc.pdf", "pins, PGOOD, input range, output selection"),
       extra_sources=[("SparkFun Energy Harvester schematic (PDF)", "https://cdn.sparkfun.com/assets/3/7/e/2/6/energy_harvester-v12.pdf", "header pins and jumpers"),
                      ("SparkFun Energy Harvester Eagle schematic", gh(9946, "Hardware/SparkFun_Energy_Harvester_Breakout-LTC3588.sch"), "net names: VCC (VOUT), EN (PGOOD), D0, D1")],
       wiring=[dict(pin="VIN", to=f"{UNO}:5V"), dict(pin="GND", to=f"{UNO}:GND_1"), dict(pin="EN", to=f"{UNO}:D2")],
       sketch=LTC_SKETCH, sketch_name="read_pgood", code_title="Watch the power-good output",
       chip_text="The LTC3588-1 from Linear Technology: a piezoelectric energy harvesting power supply with a hysteretic buck converter (product page).",
       note="The inductor and capacitors are drawn as simple boxes. The two output-select solder jumpers are not modelled as pins.")

    # ------------------------------------------------------------ 10. Opto-isolator
    bd(9118, "sparkfun-opto-isolator-breakout", "Opto-isolator breakout (SparkFun)", "ILD213T",
       "A two-channel optical isolator board: a signal on the input side switches a separate high-voltage side, with no electrical connection between them.",
       [["Channels", "two (product page)"], ["Optocoupler", "Vishay ILD213T dual phototransistor coupler (product page, datasheet)"],
        ["Isolation test voltage", "4000 VRMS (datasheet)"], ["Collector-emitter breakdown", "70 V (datasheet)"], ["Board", "15.24 x 12.7 mm (Eagle file)"]],
       ["The two sides must not share a ground: keep HVG (high-voltage ground) and the input GND separate, or the isolation is lost.",
        "The board adds transistors so the output follows the input: a normal optocoupler would invert the signal (product page).",
        "The optocoupler's own collector-emitter breakdown is 70 V (datasheet), so do not exceed that on the HV side; SparkFun does not publish a separate HV rating.",
        "The NC pad on the input header is not connected."],
       [("JP1", ["HVG", "OUT2", "HV", "OUT1"]), ("JP2", ["NC", "IN1", "IN2", "GND"])],
       {"HVG": ("lead", "Ground of the high-voltage side (schematic net HV-GND), isolated from the input GND."),
        "OUT2": ("lead", "Output of channel 2 on the high-voltage side: follows IN2 (product page)."),
        "HV": ("lead", "Supply of the high-voltage side (the schematic names this net VCC): output pulled up to this voltage when on."),
        "OUT1": ("lead", "Output of channel 1 on the high-voltage side: follows IN1 (product page)."),
        "NC": ("lead", "Not connected."),
        "IN1": ("sig_in", "Channel 1 input: what you put in is copied to OUT1 at the higher voltage (product page)."),
        "IN2": ("sig_in", "Channel 2 input: copied to OUT2 at the higher voltage (product page).")},
       guide=None, accepts=(3.0, 5.5), category="module", interfaces=("Digital",), logic_v=5.0, drives=0,
       datasheet=("Vishay ILD205T to ILD213T datasheet (SparkFun copy)", CDN + "f/3/c/b/d/ild205t.pdf", "BVCEO 70 V, isolation 4000 VRMS, dual channel SOIC-8"),
       extra_sources=[("SparkFun Opto-isolator breakout schematic (PDF)", CDN + "d/e/4/5/e/Optoisolator-v12.pdf", "header pins and the inverting transistors"),
                      ("SparkFun Opto-isolator Eagle schematic", gh(9118, "Hardware/SparkFun_Opto_Isolator_Breakout.sch"), "net names of the header pins")],
       wiring=[dict(pin="IN1", to=f"{UNO}:D8"), dict(pin="GND", to=f"{UNO}:GND_1")],
       sketch=OPTO_SKETCH, sketch_name="blink_isolated", code_title="Switch the isolated side",
       chip_text="The ILD213T from Vishay: a dual-channel phototransistor optocoupler in an SOIC-8 package (product page).",
       note="The four transistors and the resistors are drawn as simple boxes.")

    # ------------------------------------------------------------ 11/12. Qwiic Button
    for pid, cid, colour_name in ((15932, "sparkfun-qwiic-button-red", "red"), (16842, "sparkfun-qwiic-button-green", "green")):
        bd(pid, cid, f"Qwiic Button, {colour_name} LED (SparkFun)", "ATtiny84",
           f"A 12 mm tactile button with a built-in {colour_name} LED, on I2C: it debounces for you, keeps a FIFO of presses and can raise an interrupt.",
           [["Button", "12 mm button with a built-in LED, rated for 50 mA (product page)"], ["I2C address", "0x6F factory set; four address jumpers and software can change it (guide)"],
            ["Interrupt", "active low, configurable for press or click (guide)"], ["Board", "25.4 x 25.4 mm (Eagle file)"]],
           ["The default address is 0x6F. Closing the A0 to A3 jumpers changes it (A0 closed gives 0x6E, guide), so several buttons can share a bus.",
            "The INT pin is active low and goes low on a button press or click, as configured (guide); it is only on the 0.1 inch header, not on the Qwiic cable.",
            "It is a Qwiic board: a 3.3 V system with no regulator. Power it from 3.3 V. " + I2C_PU,
            "The ISP pads on the back are for reprogramming the board's ATtiny84 and are not modelled as pins."],
           [("J1", ["SCL", "SDA", "3.3V@3V3", "GND"]), ("J5", ["INT#-[<-04@INT"])],
           {"3.3V": ("power", "3.3 V supply in. This board has no regulator: give it 3.3 V, not 5 V."),
            "INT#-[<-04": ("sig_out", "Interrupt output, active low (guide). It can be set to go low on a press or on a click.", {"drives_v": 0})},
           guide=LEARN + "sparkfun-qwiic-button-hookup-guide", accepts=(3.0, 3.6),
           extra_sources=[("SparkFun Qwiic Button schematic (PDF)", CDN + "8/b/a/2/f/Qwiic_Button.pdf", "header pins, jumpers"),
                          ("SparkFun Qwiic Button I2C register map (PDF)", CDN + "learn_tutorials/1/1/0/8/Qwiic_Button_I2C_Register_Map.pdf", "default address 0x6F")],
           expect="Expect 0x6F.",
           chip_text="The ATtiny84 microcontroller on the board runs the debounce, FIFO and I2C firmware (guide).",
           guide_used_for="address jumpers, interrupt, button and LED (the guide's hardware overview)")


if __name__ == "__main__":
    run()
