// Seed tray monitor on the Pico. Soil probe on ADC0 (GP26), BME280 and BH1750 on I2C0
// (SDA GP4, SCL GP5), OLED 128x32 on the same bus. A relay on GP14 runs the pump,
// and an LED on GP15 shows a dry tray.
#include <Wire.h>
#include <Adafruit_BME280.h>
#include <BH1750.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const int SOIL_PIN = 26;
const int PUMP_PIN = 14;
const int DRY_LED = 15;
const int AIR_RAW = 2600;     // probe in dry air: calibrate
const int WATER_RAW = 1200;   // probe in a glass of water: calibrate
const int DRY_PERCENT = 30;
const unsigned long PUMP_MS = 6000;
const unsigned long SOAK_MS = 600000UL;   // 10 minutes between waterings

Adafruit_BME280 bme;
BH1750 lightMeter;
Adafruit_SSD1306 display(128, 32, &Wire, -1);

unsigned long lastWater = 0;
bool pumpOn = false;
unsigned long pumpOffAt = 0;
bool bmeOK = false;

int soilPercent() {
  long sum = 0;
  for (int i = 0; i < 8; i++) sum += analogRead(SOIL_PIN);
  int raw = sum / 8;
  int pct = map(raw, AIR_RAW, WATER_RAW, 0, 100);
  return constrain(pct, 0, 100);
}

void showStatus(int soil, float tC, float rh, float lux) {
  display.clearDisplay();
  display.setTextSize(1);
  display.setTextColor(SSD1306_WHITE);
  display.setCursor(0, 0);
  display.print("Soil ");
  display.print(soil);
  display.print("%  ");
  display.print(pumpOn ? "PUMP" : "");
  display.setCursor(0, 11);
  if (bmeOK) {
    display.print(tC, 1);
    display.print("C  ");
    display.print(rh, 0);
    display.print("% RH");
  } else {
    display.print("no BME280");
  }
  display.setCursor(0, 22);
  display.print(lux, 0);
  display.print(" lux");
  display.display();
}

void setup() {
  pinMode(PUMP_PIN, OUTPUT);
  pinMode(DRY_LED, OUTPUT);
  digitalWrite(PUMP_PIN, LOW);
  digitalWrite(DRY_LED, LOW);
  analogReadResolution(12);

  Serial.begin(115200);
  Wire.setSDA(4);
  Wire.setSCL(5);
  Wire.begin();

  bmeOK = bme.begin(0x76) || bme.begin(0x77);
  lightMeter.begin(BH1750::CONTINUOUS_HIGH_RES_MODE);
  if (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
    Serial.println("No OLED found. Check GP4, GP5 and 3V3.");
    while (true) delay(1000);
  }
  lastWater = millis() - SOAK_MS;   // allow the first watering at once
}

void loop() {
  int soil = soilPercent();
  float tC = bmeOK ? bme.readTemperature() : 0;
  float rh = bmeOK ? bme.readHumidity() : 0;
  float lux = lightMeter.readLightLevel();

  bool dry = soil < DRY_PERCENT;
  digitalWrite(DRY_LED, dry ? HIGH : LOW);

  if (pumpOn && millis() >= pumpOffAt) {
    digitalWrite(PUMP_PIN, LOW);
    pumpOn = false;
  }
  if (!pumpOn && dry && millis() - lastWater >= SOAK_MS) {
    digitalWrite(PUMP_PIN, HIGH);
    pumpOn = true;
    pumpOffAt = millis() + PUMP_MS;
    lastWater = millis();
  }

  showStatus(soil, tC, rh, lux);
  Serial.print("soil ");
  Serial.print(soil);
  Serial.print("%  lux ");
  Serial.print(lux, 0);
  Serial.print("  pump ");
  Serial.println(pumpOn ? "on" : "off");
  delay(1000);
}
