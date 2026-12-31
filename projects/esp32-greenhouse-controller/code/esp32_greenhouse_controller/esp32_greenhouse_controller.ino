// Greenhouse controller on an ESP32 DevKitC.
// Soil moisture on GPIO34, pump MOSFET gate on GPIO25, status LED on GPIO26,
// BME280 + BH1750 + SSD1306 OLED on the I2C bus (SDA GPIO21, SCL GPIO22).

#include <Wire.h>
#include <Adafruit_BME280.h>
#include <BH1750.h>
#include <Adafruit_SSD1306.h>

const int SOIL_PIN = 34;
const int PUMP_PIN = 25;
const int STATUS_LED = 26;
const int SDA_PIN = 21;
const int SCL_PIN = 22;

const int SOIL_DRY = 3000;          // raw reading in dry air (calibrate)
const int SOIL_WET = 1400;          // raw reading in a glass of water (calibrate)
const int WATER_BELOW = 30;         // water when the soil is below this percent
const unsigned long PUMP_MS = 4000;       // length of one watering run
const unsigned long COOLDOWN_MS = 60000;  // wait this long between runs

Adafruit_BME280 bme;
BH1750 lightMeter;
Adafruit_SSD1306 display(128, 32, &Wire, -1);

bool pumping = false;
unsigned long pumpStart = 0;
unsigned long lastRun = 0;
int soil = 0;
float airTemp = 0, airHum = 0, lux = 0;

int readSoilPercent() {
  long sum = 0;
  for (int i = 0; i < 16; i++) sum += analogRead(SOIL_PIN);
  int raw = sum / 16;
  return constrain(map(raw, SOIL_DRY, SOIL_WET, 0, 100), 0, 100);
}

void updatePump(unsigned long now) {
  if (!pumping && soil < WATER_BELOW && now - lastRun >= COOLDOWN_MS && now > COOLDOWN_MS) {
    pumping = true;
    pumpStart = now;
    digitalWrite(PUMP_PIN, HIGH);
  }
  if (pumping && now - pumpStart >= PUMP_MS) {
    pumping = false;
    lastRun = now;
    digitalWrite(PUMP_PIN, LOW);
  }
  digitalWrite(STATUS_LED, pumping ? HIGH : LOW);
}

void drawScreen() {
  display.clearDisplay();
  display.setTextSize(1);
  display.setTextColor(SSD1306_WHITE);
  display.setCursor(0, 0);
  display.print("Soil ");
  display.print(soil);
  display.print("%  ");
  display.print(pumping ? "PUMP ON" : "pump off");
  display.setCursor(0, 8);
  display.print("Air ");
  display.print(airTemp, 1);
  display.print("C  ");
  display.print(airHum, 0);
  display.print("% RH");
  display.setCursor(0, 16);
  display.print("Light ");
  display.print(lux, 0);
  display.print(" lx");
  display.setCursor(0, 24);
  unsigned long wait = (lastRun + COOLDOWN_MS > millis()) ? (lastRun + COOLDOWN_MS - millis()) / 1000 : 0;
  display.print("Next check ");
  display.print(wait);
  display.print(" s");
  display.display();
}

void setup() {
  Serial.begin(115200);
  pinMode(PUMP_PIN, OUTPUT);
  pinMode(STATUS_LED, OUTPUT);
  digitalWrite(PUMP_PIN, LOW);
  digitalWrite(STATUS_LED, LOW);

  Wire.begin(SDA_PIN, SCL_PIN);
  if (!bme.begin(0x77)) Serial.println("BME280 not found at 0x77");
  if (!lightMeter.begin(BH1750::CONTINUOUS_HIGH_RES_MODE)) Serial.println("BH1750 not found");
  if (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) Serial.println("OLED not found");
}

void loop() {
  unsigned long now = millis();
  soil = readSoilPercent();
  airTemp = bme.readTemperature();
  airHum = bme.readHumidity();
  lux = lightMeter.readLightLevel();
  updatePump(now);
  drawScreen();

  Serial.print("soil=");
  Serial.print(soil);
  Serial.print(" temp=");
  Serial.print(airTemp, 1);
  Serial.print(" hum=");
  Serial.print(airHum, 0);
  Serial.print(" lux=");
  Serial.println(lux, 0);
  delay(1000);
}
