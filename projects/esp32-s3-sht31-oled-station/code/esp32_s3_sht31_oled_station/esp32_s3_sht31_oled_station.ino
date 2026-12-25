// Climate station: an SHT31 (0x44) and a 128 x 32 OLED (0x3C) share the ESP32-S3's I2C bus.
// Wiring: both VIN to 3V3, both GND to GND, SCL to GPIO9, SDA to GPIO8.
#include <Wire.h>
#include <Adafruit_SHT31.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const int SDA_PIN = 8;
const int SCL_PIN = 9;

Adafruit_SHT31 sht;
Adafruit_SSD1306 display(128, 32, &Wire, -1);

void setup() {
  Serial.begin(115200);
  Wire.begin(SDA_PIN, SCL_PIN);

  if (!sht.begin(0x44)) {
    Serial.println("No SHT31 at 0x44. Check SDA 8, SCL 9, 3V3 and GND.");
    while (true) delay(1000);
  }
  if (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
    Serial.println("No OLED at 0x3C. Check SDA 8, SCL 9, 3V3 and GND.");
    while (true) delay(1000);
  }
  display.setTextColor(SSD1306_WHITE);
}

void loop() {
  float tempC = sht.readTemperature();
  float humidity = sht.readHumidity();

  display.clearDisplay();
  if (isnan(tempC) || isnan(humidity)) {
    display.setTextSize(1);
    display.setCursor(0, 12);
    display.print("Sensor read failed");
    Serial.println("SHT31 read failed");
  } else {
    display.setTextSize(2);
    display.setCursor(0, 2);
    display.print(tempC, 1);
    display.print(" C");
    display.setTextSize(1);
    display.setCursor(0, 22);
    display.print("Humidity ");
    display.print(humidity, 0);
    display.print(" %");

    Serial.print("T ");
    Serial.print(tempC, 2);
    Serial.print(" C  RH ");
    Serial.print(humidity, 1);
    Serial.println(" %");
  }
  display.display();
  delay(2000);
}
