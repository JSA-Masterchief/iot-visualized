// Bread proofing box: SHT31 temperature and humidity, heater and fan relays, OLED status.
// Wiring: SHT31 VIN -> 3V3, GND -> GND_3, SDA -> GP4, SCL -> GP5 (address 0x44)
//         OLED VCC -> 3V3, GND -> GND_13, SDA -> GP4, SCL -> GP5 (address 0x3C)
//         stage button one leg -> GP14, diagonal leg -> GND_13 (INPUT_PULLUP, press reads LOW)
//         heater relay VCC -> VBUS, GND -> GND_8, D -> GP15
//         fan relay VCC -> VBUS, GND -> GND_8, D -> GP16
//         status LED anode through 220 Ohm -> GP13, cathode -> GND_18

#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include <Adafruit_SHT31.h>

const int STAGE_BUTTON = 14;
const int HEATER_PIN = 15;
const int FAN_PIN = 16;
const int LAMP_PIN = 13;

const int STAGE_COUNT = 2;
const float STAGE_TEMP_C[STAGE_COUNT] = {24.0, 28.0};
const char* STAGE_NAME[STAGE_COUNT] = {"Warm rise", "Proof"};
const float BAND_C = 0.5;                         // heater turns on below target - band, off above target + band

const unsigned long FAN_CYCLE_MS = 600000UL;      // the fan runs every ten minutes
const unsigned long FAN_ON_MS = 120000UL;         // for the first two minutes of each cycle
const unsigned long READ_EVERY_MS = 2000;
const unsigned long DRAW_EVERY_MS = 500;
const unsigned long DEBOUNCE_MS = 30;

Adafruit_SHT31 sht31 = Adafruit_SHT31();
Adafruit_SSD1306 display(128, 64, &Wire, -1);

int stage = 0;
bool heaterOn = false;
float tempC = NAN;
float humidity = NAN;
unsigned long startedAt = 0;
unsigned long lastRead = 0;
unsigned long lastDraw = 0;

bool lastRaw = false;
bool stable = false;
unsigned long changedAt = 0;

// True on the press edge of the stage button, after a debounce.
bool stagePressed(unsigned long now) {
  bool raw = (digitalRead(STAGE_BUTTON) == LOW);
  if (raw != lastRaw) {
    lastRaw = raw;
    changedAt = now;
  }
  if (now - changedAt >= DEBOUNCE_MS && raw != stable) {
    stable = raw;
    return raw;
  }
  return false;
}

void drawScreen(unsigned long now, bool fanOn) {
  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);

  display.setTextSize(1);
  display.setCursor(0, 0);
  display.print(STAGE_NAME[stage]);
  display.print("  target ");
  display.print(STAGE_TEMP_C[stage], 1);
  display.print(" C");

  display.setTextSize(2);
  display.setCursor(0, 14);
  if (isnan(tempC)) {
    display.print("-- C");
  } else {
    display.print(tempC, 1);
    display.print(" C");
  }

  display.setTextSize(1);
  display.setCursor(0, 40);
  if (isnan(humidity)) {
    display.print("RH --");
  } else {
    display.print("RH ");
    display.print(humidity, 0);
    display.print("%");
  }
  display.print("   fan ");
  display.print(fanOn ? "on" : "off");

  display.setCursor(0, 54);
  display.print(heaterOn ? "heat ON " : "heat off");
  display.print("   up ");
  display.print((now - startedAt) / 60000UL);
  display.print(" min");

  display.display();
}

void setup() {
  pinMode(STAGE_BUTTON, INPUT_PULLUP);
  pinMode(HEATER_PIN, OUTPUT);
  pinMode(FAN_PIN, OUTPUT);
  pinMode(LAMP_PIN, OUTPUT);
  digitalWrite(HEATER_PIN, LOW);
  digitalWrite(FAN_PIN, LOW);
  digitalWrite(LAMP_PIN, LOW);

  sht31.begin(0x44);
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  display.clearDisplay();
  display.display();
  startedAt = millis();
}

void loop() {
  unsigned long now = millis();

  if (stagePressed(now)) {
    stage = (stage + 1) % STAGE_COUNT;
  }

  if (now - lastRead >= READ_EVERY_MS) {
    lastRead = now;
    tempC = sht31.readTemperature();
    humidity = sht31.readHumidity();

    // Heater with a band around the target. With no reading it stays off.
    if (isnan(tempC)) {
      heaterOn = false;
    } else if (!heaterOn && tempC < STAGE_TEMP_C[stage] - BAND_C) {
      heaterOn = true;
    } else if (heaterOn && tempC > STAGE_TEMP_C[stage] + BAND_C) {
      heaterOn = false;
    }
  }

  bool fanOn = (now % FAN_CYCLE_MS) < FAN_ON_MS;
  digitalWrite(HEATER_PIN, heaterOn ? HIGH : LOW);
  digitalWrite(FAN_PIN, fanOn ? HIGH : LOW);
  digitalWrite(LAMP_PIN, heaterOn ? HIGH : LOW);

  if (now - lastDraw >= DRAW_EVERY_MS) {
    lastDraw = now;
    drawScreen(now, fanOn);
  }
}
