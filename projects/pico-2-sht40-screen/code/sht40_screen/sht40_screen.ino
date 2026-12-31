// Temperature and humidity on a Pico 2. SHT40 (0x44) and a 128x32 OLED (0x3C) on
// I2C0 (SDA GP4, SCL GP5). A new reading appears every two seconds.
#include <Wire.h>
#include <Adafruit_SHT4x.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

Adafruit_SHT4x sht4;
Adafruit_SSD1306 display(128, 32, &Wire, -1);

const char* comfortWord(float rh) {
  if (rh < 30) return "dry";
  if (rh <= 60) return "comfortable";
  return "humid";
}

void setup() {
  Serial.begin(115200);
  Wire.setSDA(4);
  Wire.setSCL(5);
  Wire.begin();
  if (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
    while (true) delay(1000);
  }
  if (!sht4.begin()) {
    display.clearDisplay();
    display.setTextColor(SSD1306_WHITE);
    display.setCursor(0, 0);
    display.print("No SHT40 found");
    display.display();
    while (true) delay(1000);
  }
  sht4.setPrecision(SHT4X_HIGH_PRECISION);
}

void loop() {
  sensors_event_t humidity, temp;
  sht4.getEvent(&humidity, &temp);
  float tC = temp.temperature;
  float rh = humidity.relative_humidity;

  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(2);
  display.setCursor(0, 0);
  display.print(tC, 1);
  display.print("C");
  display.setTextSize(1);
  display.setCursor(0, 20);
  display.print(rh, 0);
  display.print("% RH  ");
  display.print(comfortWord(rh));
  display.display();

  Serial.print(tC, 2);
  Serial.print(" C  ");
  Serial.print(rh, 1);
  Serial.println(" %RH");
  delay(2000);
}
