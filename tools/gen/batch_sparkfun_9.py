"""Batch: SparkFun Qwiic sensor breakouts, part 3 (sparkfun4 group, round 15).

    python batch_sparkfun_9.py <folder with <product id>.brd files>

Same method as batch_sparkfun_7.py (whose EG table pins each Eagle file to a commit on github.com/sparkfun).
"""
from batch_sparkfun_7 import bd, gh, EG, LEARN, CDN, RAWGH, Q33  # noqa: F401


def run():
    # ------------------------------------------------------------ 1. AS6212
    bd(18521, "sparkfun-as6212-qwiic", "AS6212 temperature sensor (SparkFun Qwiic)", "AS6212",
       "A digital thermometer from ams OSRAM that is accurate to 0.2 C around room temperature, with an alert output and eight selectable I2C addresses.",
       [["Accuracy", "+/-0.2 C from -10 C to 65 C (product page)"], ["Operating temperature", "-10 C to 125 C (product page)"], ["Operating voltage", "1.7 V to 3.6 V (product page)"],
        ["Current", "6 uA typical, 0.1 uA standby (product page)"], ["I2C address", "0x48 default, eight selectable (product page)"], ["Board", "25.4 x 25.4 mm (Eagle file)"]],
       ["It is a 1.7 V to 3.6 V part (product page). Give it 3.3 V, not 5 V.",
        "The alert pin (ALERT/ADD1 on the chip) is both the alert output and an address-select input (datasheet), so wiring it to a load changes the address.",
        "ADD0 is an address select input (datasheet pin ADD0): leave it alone for the default 0x48.",
        "It measures the temperature of the chip on the board, so heat from nearby parts or from your fingers shows up in the reading."],
       [("J1", ["GND", "3V3", "SDA", "SCL"]), ("J4", ["ALRT/AD1"]), ("J5", ["ADD0"])],
       {"3V3": ("power", "3.3 V supply in. The product page gives 1.7 V to 3.6 V.", {"accepts": [1.7, 3.6]}),
        "ALRT/AD1": ("io", "Alert output and address select 1 (the chip's ALERT/ADD1 pin, datasheet). Leave it alone for the default address."),
        "ADD0": ("sig_in", "Address select 0 (datasheet pin ADD0). The board is set for 0x48; the datasheet says the chip supports eight addresses.")},
       guide=None, accepts=(1.7, 3.6),
       datasheet=("ams OSRAM AS621x datasheet (SparkFun copy)", CDN + "f/a/6/c/8/AS621x_DS000677_2-00.pdf", "pin description: ALERT/ADD1, ADD0, VDD, SDA, SCL"),
       extra_sources=[("SparkFun AS6212 Qwiic schematic (PDF)", CDN + "d/b/6/e/6/Sparkfun_AS6212_Qwiic-Schematic.pdf", "header pins")],
       expect="Expect 0x48.",
       chip_text="The AS6212 from ams OSRAM: a digital temperature sensor with an alert output (product page).")

    # ------------------------------------------------------------ 2. MLX90640
    bd(14844, "sparkfun-mlx90640-qwiic", "MLX90640 thermal camera, 55 degree (SparkFun Qwiic)", "MLX90640",
       "A 32x24 pixel infrared thermal camera from Melexis on I2C. It gives a temperature for each of 768 pixels, so you can see warm and cold spots.",
       [["Operating voltage", "3 V to 3.6 V (product page)"], ["Current", "about 18 mA (product page)"], ["Field of view", "55 x 35 degrees on this version (product page)"],
        ["Measurement range", "-40 to 300 C (product page)"], ["Resolution", "+/-1.5 C (product page)"], ["Refresh rate", "0.5 Hz to 64 Hz (product page)"],
        ["I2C address", "0x33 (product page)"], ["Board", "25.4 x 25.4 mm (Eagle file)"]],
       ["It is a 3.3 V part (3 V to 3.6 V on the product page). Do not give it 5 V.",
        "It needs a lot of memory: the guide says you need a microcontroller with 20,000 bytes or more of RAM, so a plain Arduino Uno cannot process it. Use a bigger board.",
        "This is the 55 degree field-of-view version. SparkFun also sells a 110 degree version (a different product).",
        "The product page lists about 18 mA of current draw, which is more than most Qwiic sensors, so give it a supply that can deliver it."],
       [("J3", ["GND", "3.3V", "SDA", "SCL"])],
       {"3.3V": ("power", "3.3 V supply in. The product page gives 3 V to 3.6 V.", {"accepts": [3.0, 3.6]})},
       guide=LEARN + "qwiic-ir-array-mlx90640-hookup-guide", accepts=(3.0, 3.6),
       datasheet=("Melexis MLX90640 datasheet (SparkFun copy)", CDN + "3/1/c/6/f/MLX90640-Datasheet.pdf", "the chip itself"),
       extra_sources=[("SparkFun MLX90640 55 degree schematic (PDF)", CDN + "9/0/b/e/7/sparkfun-mlx90640-qwiic-breakout-55.pdf", "header pins")],
       expect="Expect 0x33.",
       chip_text="The MLX90640 from Melexis: a 32x24 far-infrared thermal sensor array (product page).",
       note="The Eagle file is shared with the 110 degree version; only the sensor differs.")

    # ------------------------------------------------------------ 3. Grid-EYE AMG8833
    bd(14568, "sparkfun-grideye-amg8833-qwiic", "Grid-EYE AMG8833 infrared array (SparkFun Qwiic)", "AMG88",
       "An 8x8 grid of infrared thermopile sensors from Panasonic: a very low-resolution heat camera that can see where a person is within about 7 m.",
       [["Array", "8x8 thermopile array (product page)"], ["Temperature range", "0 C to 80 C (product page)"], ["Accuracy", "+/-2.5 C (product page)"],
        ["Human detection distance", "7 m or less (product page)"], ["Voltage", "1.6 V to 3.6 V at start-up, 1.5 V to 3.6 V timekeeping (product page)"], ["Current", "4.5 mA (product page)"],
        ["I2C address", "0x69 default (open jumper), 0x68 with the jumper closed (product page)"], ["Board", "25.4 x 25.4 mm (Eagle file)"]],
       ["It is a 3.3 V part (1.6 V to 3.6 V on the product page). Do not give it 5 V.",
        "The pin labels warn that SDA and SCL voltages should not exceed the power supply (guide), so a 5 V board needs a level shifter.",
        "Closing the address jumper moves the address from 0x69 to 0x68 (product page).",
        "It shows heat, not a picture: an 8x8 grid gives 64 temperature values."],
       [("J3", ["GND", "3.3V", "SDA", "SCL"]), ("J1", ["INT"])],
       {"3.3V": ("power", "3.3 V supply in. The product page gives 1.6 V to 3.6 V.", {"accepts": [1.6, 3.6]}),
        "INT": ("sig_out", "Interrupt output, a digital output (guide). The guide's example reads an interrupt array to find which pixels pass a threshold.")},
       guide=LEARN + "qwiic-grid-eye-infrared-array-amg88xx-hookup-guide", accepts=(1.6, 3.6),
       datasheet=("Panasonic Grid-EYE datasheet (SparkFun copy)", CDN + "4/1/c/0/1/Grid-EYE_Datasheet.pdf", "the chip itself"),
       extra_sources=[("SparkFun Grid-EYE schematic (PDF)", CDN + "4/4/3/5/d/SparkFun_Grid-EYE_Infrared_Array_Breakout.pdf", "header pins")],
       expect="Expect 0x69 (0x68 if the jumper is closed).",
       chip_text="The Panasonic Grid-EYE AMG8833: an 8x8 infrared thermopile array (product page).")

    # ------------------------------------------------------------ 4. MLX90393
    bd(14571, "sparkfun-mlx90393-qwiic", "MLX90393 3-axis magnetometer (SparkFun Qwiic)", "MLX90393",
       "A three-axis magnetic field sensor from Melexis on I2C or SPI, for compasses, joysticks and position sensing with a magnet.",
       [["Operating voltage", "2.2 V to 3.6 V (product page)"], ["Current", "100 uA typical (product page)"], ["Operating temperature", "-20 C to 85 C (product page)"],
        ["Resolution", "0.161 uT (product page)"], ["I2C address", "listed as 0xC0 on the product page; datasheet 7-bit addresses for the chip are 0x0C to 0x0F"], ["Board", "25.4 x 25.4 mm (Eagle file)"]],
       ["It is a 3.3 V part (2.2 V to 3.6 V on the product page). Do not give it 5 V.",
        "The product page's 0xC0 is not what Arduino's 7-bit scan shows. The datasheet gives 7-bit addresses 0x0C to 0x0F depending on the A0 and A1 jumpers, so expect a scan to find 0x0C.",
        "To use SPI, cut the chip-select trace jumper and tie CS low (guide). CS is tied high for I2C.",
        "The two sides of the board each have a header: one is I2C plus INT and TRIG, the other is SPI. The Qwiic connectors carry only I2C."],
       [("J1", ["GND", "3.3V", "SDA", "SCL", "INT", "TRIG"]), ("J2", ["GND", "3.3V", "SCLK", "MOSI", "MISO", "CS"])],
       {"3.3V": ("power", "3.3 V supply in. The guide says it should be between 2.2 V and 3.6 V.", {"accepts": [2.2, 3.6]}),
        "INT": ("sig_out", "Interrupt output, active high (guide). Also configurable as a data-ready pin."),
        "TRIG": ("io", "Trigger pin, active high (guide). Also configurable as an interrupt pin."),
        "SCLK": ("sig_in", "SPI clock (the guide calls the I2C clock pin SCL/SCLK)."),
        "MOSI": ("sig_in", "SPI data into the sensor."),
        "MISO": ("sig_out", "SPI data out of the sensor."),
        "CS": ("sig_in", "Chip select. The guide says it is tied high for I2C; to use SPI, cut the trace jumper and tie it low.")},
       guide=LEARN + "qwiic-magnetometer-mlx90393-hookup-guide", accepts=(2.2, 3.6), interfaces=("I2C", "SPI"),
       datasheet=("Melexis MLX90393 datasheet (SparkFun copy)", CDN + "2/2/4/d/6/MLX90393-Datasheet-Melexis_revision_003.pdf", "7-bit I2C addresses 0x0C to 0x0F"),
       extra_sources=[("SparkFun Qwiic MLX90393 schematic (PDF)", CDN + "b/b/3/5/a/Qwiic_MLX90393_Magnetometer.pdf", "header pins")],
       expect="The product page lists 0xC0; expect the scan to show 0x0C.",
       chip_text="The MLX90393 from Melexis: a three-axis Hall-effect magnetometer with a built-in converter (product page).")

    # ------------------------------------------------------------ 5. MMA8452Q
    bd(14587, "sparkfun-mma8452q-qwiic", "MMA8452Q accelerometer (SparkFun Qwiic)", "MMA8452Q",
       "A 3-axis accelerometer with 12-bit output on I2C, with two programmable interrupts for tap, orientation and motion. A good first accelerometer.",
       [["Range", "+/-2 g, +/-4 g or +/-8 g, selectable (product page)"], ["Resolution", "12-bit and 8-bit output (product page)"], ["Output data rate", "1.56 Hz to 800 Hz (product page)"],
        ["Supply", "1.95 V to 3.6 V (product page)"], ["Interface voltage", "1.6 V to 3.6 V (product page)"], ["I2C address", "0x1D default (open jumper), 0x1C with the jumper closed (guide)"],
        ["Board", "25.4 x 25.4 mm (Eagle file)"]],
       ["It is a 3.3 V part (1.95 V to 3.6 V). Do not give it 5 V.",
        "The pin labels warn that SDA and SCL voltages should not exceed the power supply (guide).",
        "Closing the address jumper changes the address from 0x1D to 0x1C (guide).",
        "The two interrupts can each signal data ready, orientation change, tap and more (guide); leave them unconnected if your code polls."],
       [("J5", ["GND", "3.3V", "SDA", "SCL"]), ("J1", ["INT1", "INT2"])],
       {"3.3V": ("power", "3.3 V supply in. The product page gives 1.95 V to 3.6 V.", {"accepts": [1.95, 3.6]}),
        "INT1": ("sig_out", "Programmable interrupt 1: can indicate data ready, orientation change, tap and more (guide)."),
        "INT2": ("sig_out", "Programmable interrupt 2: can indicate data ready, orientation change, tap and more (guide).")},
       guide=LEARN + "qwiic-accelerometer-mma8452q-hookup-guide", accepts=(1.95, 3.6),
       datasheet=("NXP MMA8452Q datasheet (SparkFun copy)", "https://cdn.sparkfun.com/datasheets/Sensors/Accelerometers/MMA8452Q-rev8.1.pdf", "supply range, interrupts, I2C address"),
       extra_sources=[("SparkFun Qwiic MMA8452Q schematic (PDF)", CDN + "f/5/1/8/8/Qwiic_Accelerometer-MMA8452Q.pdf", "header pins")],
       expect="Expect 0x1D (0x1C if the jumper is closed).",
       chip_text="The MMA8452Q from NXP: a 12-bit three-axis accelerometer with motion and orientation detection (product page).")

    # ------------------------------------------------------------ 6. BMA400
    bd(21208, "sparkfun-bma400-qwiic", "BMA400 accelerometer (SparkFun Qwiic)", "BMA400",
       "An ultra-low-power 3-axis accelerometer from Bosch with step counting, activity recognition and tap detection built in, on I2C.",
       [["Supply", "1.72 V to 3.6 V (product page)"], ["Ranges", "+/-2, +/-4, +/-8, +/-16 g (product page)"], ["Output data rate", "12.5 Hz to 800 Hz in Normal mode, 25 Hz in Low-Power mode (product page)"],
        ["I2C address", "0x14 default, 0x15 alternate (product page)"], ["Features", "step counter, activity recognition, tap and double tap (product page)"], ["Board", "25.4 x 25.4 mm (Eagle file)"]],
       ["It is a 3.3 V part (1.72 V to 3.6 V on the product page). Do not give it 5 V.",
        "Moving the ADR jumper to the alternate pad gives 0x15; opening it completely switches the board to SPI (guide), and then I2C stops working.",
        "SPI is disabled by default (product page) and uses the same header pads as I2C: SDA/PICO, SCL/SCK, ADR/POCI and CS.",
        "This is the standard 1 inch board with both INT1 and INT2 on its header. The Micro version routes only INT1 (guide)."],
       [("J3", ["GND", "3V3", "SDA/PICO@SDA", "SCL/SCK@SCL", "ADR/POCI@ADR", "CS"]), ("J4", ["INT1", "INT2"])],
       {"3V3": ("power", "3.3 V supply in. The product page gives 1.72 V to 3.6 V.", {"accepts": [1.72, 3.6]}),
        "SDA/PICO": ("io", "I2C data (SDA). In SPI mode the same pad is PICO, the data into the sensor."),
        "SCL/SCK": ("sig_in", "I2C clock (SCL). In SPI mode the same pad is SCK, the SPI clock."),
        "ADR/POCI": ("io", "I2C address select (ADR): the guide says the ADR jumper sets 0x14 by default or 0x15, and open selects SPI. In SPI mode the pad is POCI, the data out of the sensor."),
        "CS": ("sig_in", "SPI chip select. Leave it alone for I2C."),
        "INT1": ("sig_out", "Interrupt output 1 (guide: the standard board routes both interrupts to header pins)."),
        "INT2": ("sig_out", "Interrupt output 2.")},
       guide=LEARN + "sparkfun-triple-axis-accelerometer-breakout---bma400-qwiic-hookup-guide", accepts=(1.72, 3.6), interfaces=("I2C", "SPI"),
       datasheet=("Bosch BMA400 datasheet (SparkFun copy)", CDN + "e/9/e/6/0/BMA400-Datasheet.pdf", "the chip itself"),
       extra_sources=[("SparkFun BMA400 Qwiic schematic (PDF)", CDN + "0/2/5/5/b/SparkFun_Triple_Axis_Accelerometer_Breakout_-_BMA400__Qwiic_.pdf", "header pins")],
       expect="Expect 0x14 (0x15 if the ADR jumper was moved).",
       chip_text="The BMA400 from Bosch Sensortec: a 12-bit three-axis accelerometer built for very low power (product page).")

    # ------------------------------------------------------------ 7. BMP384
    bd(19662, "sparkfun-bmp384-qwiic", "BMP384 pressure sensor (SparkFun Qwiic)", "BMP384",
       "A Bosch absolute pressure sensor on I2C or SPI that draws only a few microamps, for weather stations and altitude tracking.",
       [["Supply", "1.65 V to 3.6 V (product page)"], ["Current", "700 uA peak while measuring, 3.4 uA at 1 Hz in monitoring, about 2 uA in sleep (product page)"],
        ["Bus speeds", "I2C 3.4 MHz and SPI 10 MHz (product page)"], ["I2C address", "0x77 default, 0x76 alternate (product page)"], ["Extra", "internal temperature sensor (product page)"],
        ["Board", "25.4 x 25.4 mm (Eagle file)"]],
       ["It is a 3.3 V part (1.65 V to 3.6 V). Do not give it 5 V.",
        "The ADR jumper sets the address (0x77 default, 0x76 alternate); leaving it completely open selects SPI, and then I2C stops working (guide). On SPI the same pad is the data output.",
        "CSB is the SPI chip select (datasheet). The chip picks I2C or SPI from CSB, so do not pull CSB low if you use I2C.",
        "This is the standard 1 inch board. The Micro version is a different board."],
       [("J3", ["GND", "3V3", "SDI/SDA@SDA", "SCK/SCL@SCL", "SDO/ADR@ADR", "CSB", "INT"])],
       {"3V3": ("power", "3.3 V supply in. The product page gives 1.65 V to 3.6 V.", {"accepts": [1.65, 3.6]}),
        "SDI/SDA": ("io", "I2C data (SDA). The same pad is SDI, the SPI data input, in SPI mode. Also on both Qwiic connectors."),
        "SCK/SCL": ("sig_in", "I2C clock (SCL). The same pad is SCK, the SPI clock, in SPI mode. Also on both Qwiic connectors."),
        "SDO/ADR": ("io", "I2C address select (ADR): the product page gives 0x77 default and 0x76 alternate. In SPI mode the pad is SDO, the data output."),
        "CSB": ("sig_in", "SPI chip select. Leave it alone for I2C (datasheet: the interface is chosen from CSB)."),
        "INT": ("sig_out", "Interrupt output of the BMP384 (datasheet pin INT).")},
       guide=LEARN + "qwiic-pressure-sensor-bmp384-hookup-guide", accepts=(1.65, 3.6), interfaces=("I2C", "SPI"),
       datasheet=("Bosch BMP384 datasheet (SparkFun copy)", CDN + "0/c/d/5/3/bmp384-datasheet.pdf", "interface selection by CSB, interrupt pin, supply range"),
       extra_sources=[("SparkFun BMP384 Qwiic schematic (PDF)", CDN + "8/6/8/e/8/SparkFun_BMP384_Breakout.pdf", "header pins")],
       expect="Expect 0x77 (0x76 if the address was changed).",
       chip_text="The BMP384 from Bosch Sensortec: an absolute barometric pressure sensor in a small LGA package (product page).")


if __name__ == "__main__":
    run()
