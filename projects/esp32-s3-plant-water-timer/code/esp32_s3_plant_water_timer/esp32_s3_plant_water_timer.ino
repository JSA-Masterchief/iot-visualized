// Plant watering timer on an ESP32-S3.
// Soil sensor SIG on GPIO4 (ADC1). Relay D on GPIO5. Hand-water button on GPIO6 to GND.
// BME280 and OLED share I2C: SDA GPIO10, SCL GPIO9.
#include <Wire.h>
#include <Adafruit_BME280.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const int SOIL_PIN = 4;
const int RELAY_PIN = 5;
const int BUTTON_PIN = 6;
const int SDA_PIN = 10;
const int SCL_PIN = 9;
const int RELAY_ON = HIGH;          // change to LOW if your relay board clicks on when the pin is LOW
const int AIR_RAW = 3000;           // soil reading in air (calibrate)
const int WET_RAW = 1300;           // soil reading in water (calibrate)
const int DRY_PERCENT = 35;         // water when the soil is drier than this
const unsigned long PUMP_MS = 5000;
const unsigned long GAP_MS = 10UL * 60UL * 1000UL;   // at least 10 minutes between waterings

Adafruit_BME280 bme;
Adafruit_SSD1306 display(128, 32, &Wire, -1);
unsigned long pumpOffAt = 0;
unsigned long lastWatered = 0;
bool pumpOn = false;

int soilPercent() {
  long sum = 0;
  for (int i = 0; i < 8; i++) sum += analogRead(SOIL_PIN);
  int raw = sum / 8;
  int pct = map(raw, AIR_RAW, WET_RAW, 0, 100);
  return constrain(pct, 0, 100);
}

void startPump() {
  digitalWrite(RELAY_PIN, RELAY_ON);
  pumpOn = true;
  pumpOffAt = millis() + PUMP_MS;
  lastWatered = millis();
}

void stopPump() {
  digitalWrite(RELAY_PIN, RELAY_ON == HIGH ? LOW : HIGH);
  pumpOn = false;
}

void setup() {
  Serial.begin(115200);
  analogReadResolution(12);
  pinMode(RELAY_PIN, OUTPUT);
  stopPump();
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  Wire.begin(SDA_PIN, SCL_PIN);
  bme.begin(0x77);
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  display.setTextColor(SSD1306_WHITE);
}

void loop() {
  int moist = soilPercent();
  float t = bme.readTemperature();
  float h = bme.readHumidity();

  if (digitalRead(BUTTON_PIN) == LOW && !pumpOn) startPump();   // hand watering
  if (!pumpOn && moist < DRY_PERCENT && (lastWatered == 0 || millis() - lastWatered > GAP_MS)) startPump();
  if (pumpOn && millis() > pumpOffAt) stopPump();

  Serial.print("soil "); Serial.print(moist);
  Serial.print("%  temp "); Serial.print(t, 1);
  Serial.print(" C  humidity "); Serial.print(h, 0);
  Serial.print("%  pump "); Serial.println(pumpOn ? "ON" : "off");

  display.clearDisplay();
  display.setCursor(0, 0);
  display.print("Soil "); display.print(moist); display.print("%  ");
  display.println(pumpOn ? "WATER" : "");
  display.setCursor(0, 12);
  display.print("Air "); display.print(t, 1); display.print("C  "); display.print(h, 0); display.print("%");
  display.setCursor(0, 24);
  display.print(pumpOn ? "pump running" : "pump idle");
  display.display();

  delay(500);
}
