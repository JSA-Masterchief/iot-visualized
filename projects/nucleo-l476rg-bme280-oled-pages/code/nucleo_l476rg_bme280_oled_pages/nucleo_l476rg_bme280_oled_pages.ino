// Weather pages on the Nucleo-64 L476RG.
// A BME280 and a 128 x 32 OLED share the I2C bus on D14 (SDA) and D15 (SCL).
// The button on D2 flips between page 1 (temperature, humidity) and
// page 2 (pressure, altitude).
#include <Wire.h>
#include <Adafruit_BME280.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const int PAGE_BUTTON = 2;
const float SEA_LEVEL_HPA = 1013.25;

Adafruit_BME280 bme;
Adafruit_SSD1306 display(128, 32, &Wire, -1);

int page = 0;
bool lastButton = HIGH;
unsigned long lastDraw = 0;

void drawPage() {
  float tempC = bme.readTemperature();
  float humid = bme.readHumidity();
  float hpa = bme.readPressure() / 100.0;
  float altitude = bme.readAltitude(SEA_LEVEL_HPA);

  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(1);
  display.setCursor(0, 0);

  if (page == 0) {
    display.print("TEMP ");
    display.print(tempC, 1);
    display.println(" C");
    display.print("HUMID ");
    display.print(humid, 0);
    display.println(" %");
  } else {
    display.print("PRESS ");
    display.print(hpa, 1);
    display.println(" hPa");
    display.print("ALT ");
    display.print(altitude, 0);
    display.println(" m");
  }
  display.display();
}

void setup() {
  Serial.begin(115200);
  pinMode(PAGE_BUTTON, INPUT_PULLUP);
  Wire.begin();

  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  if (!bme.begin(0x76) && !bme.begin(0x77)) {
    display.clearDisplay();
    display.setCursor(0, 0);
    display.print("NO BME280");
    display.display();
    while (true) {}
  }
}

void loop() {
  bool button = digitalRead(PAGE_BUTTON);
  if (button == LOW && lastButton == HIGH) {
    page = 1 - page;
    lastDraw = 0;             // redraw straight away
    delay(30);
  }
  lastButton = button;

  if (millis() - lastDraw >= 1000) {
    lastDraw = millis();
    drawPage();
  }
}
