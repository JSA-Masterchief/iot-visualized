// Weather on an OLED: a BME280 reads temperature, humidity and pressure every 3 seconds.
// Wiring: BME280 VIN -> 5V, GND -> GND_1, SCK -> SCL, SDI -> SDA (I2C mode; SDO and CS left empty)
//         OLED VIN -> 5V, GND -> GND_2, SCL -> SCL, SDA -> SDA
// Libraries: "Adafruit BME280 Library", "Adafruit Unified Sensor", "Adafruit SSD1306", "Adafruit GFX Library"

#include <Wire.h>
#include <Adafruit_BME280.h>
#include <Adafruit_SSD1306.h>

Adafruit_BME280 bme;
Adafruit_SSD1306 display(128, 32, &Wire, -1);

void setup() {
  Serial.begin(9600);
  if (!bme.begin(0x77)) {                     // 0x76 if SDO is tied to GND
    Serial.println("BME280 not found: check wiring");
    while (true) {}
  }
  if (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
    Serial.println("OLED not found: check wiring");
    while (true) {}
  }
  display.setTextColor(SSD1306_WHITE);
}

void loop() {
  float tC = bme.readTemperature();
  float hum = bme.readHumidity();
  float hPa = bme.readPressure() / 100.0;     // Pa to hPa

  display.clearDisplay();
  display.setTextSize(1);
  display.setCursor(0, 0);
  display.print(tC, 1);
  display.print(" C   ");
  display.print(hum, 0);
  display.print(" %");
  display.setCursor(0, 14);
  display.print(hPa, 0);
  display.print(" hPa");
  display.display();

  Serial.print(tC, 1);
  Serial.print(" C, ");
  Serial.print(hum, 0);
  Serial.print(" %, ");
  Serial.print(hPa, 0);
  Serial.println(" hPa");
  delay(3000);                                // the sensor warms up if read too fast
}
