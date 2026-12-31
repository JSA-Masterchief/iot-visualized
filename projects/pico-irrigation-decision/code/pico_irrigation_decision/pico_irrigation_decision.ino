// Irrigation decision on a Pico: water only when the soil is dry, cool enough and not in full sun.
// Wiring: soil sensor VCC -> 3V3, GND -> GND_3, SIG -> GP26 (analog)
//         DS18B20 VDD -> 3V3, GND -> GND_8, DQ -> GP2, 4.7 kOhm from DQ to 3V3
//         light sensor VCC -> 3V3, GND -> GND_13, SIG -> GP27 (analog)
//         pump relay VCC -> VBUS (5 V), GND -> GND_18, D -> GP15 (active HIGH assumed)
//         manual button one leg -> GP14, diagonal leg -> GND_23 (INPUT_PULLUP, press reads LOW)
//         status LED anode through 220 Ohm -> GP13, cathode -> GND_23

#include <OneWire.h>
#include <DallasTemperature.h>

const int SOIL_PIN = 26;
const int LIGHT_PIN = 27;
const int PROBE_PIN = 2;
const int PUMP_PIN = 15;
const int MANUAL_PIN = 14;
const int LED_PIN = 13;

// Calibrate these with your sensor and your light (12-bit readings, 0 to 4095).
// The capacitive soil sensor reads higher when the soil is drier.
const int SOIL_DRY_RAW = 3000;           // reading in dry air
const int SOIL_WET_RAW = 1500;           // reading in water, up to the sensor's line
const int DRY_PERCENT = 35;              // water when the soil is below this
const float TOO_HOT_C = 28.0;            // no watering on a hot day
const int SUNNY_RAW = 2500;              // above this, the bed is in sun (check the direction)
const unsigned long WATER_MS = 10000UL;  // one automatic run
const unsigned long MANUAL_MS = 5000UL;  // one manual run
const unsigned long MIN_GAP_MS = 21600000UL;  // six hours between automatic runs
const unsigned long READ_EVERY_MS = 5000;
const unsigned long DEBOUNCE_MS = 30;

OneWire oneWire(PROBE_PIN);
DallasTemperature sensors(&oneWire);

bool pumpOn = false;
unsigned long pumpStopAt = 0;
bool hasWatered = false;
unsigned long lastWatered = 0;
unsigned long lastRead = 0;
float tempC = 20.0;
int soilPercent = 50;
int light = 0;
const char* lastReason = "starting";

bool lastRaw = false;
bool stable = false;
unsigned long changedAt = 0;

int readSoilPercent() {
  int raw = analogRead(SOIL_PIN);
  int pct = map(raw, SOIL_DRY_RAW, SOIL_WET_RAW, 0, 100);   // dry raw is high, wet raw is low
  if (pct < 0) pct = 0;
  if (pct > 100) pct = 100;
  return pct;
}

// True on the press edge of the manual button, after a debounce.
bool manualPressed(unsigned long now) {
  bool raw = (digitalRead(MANUAL_PIN) == LOW);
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

void startPump(unsigned long now, unsigned long runMs, const char* reason) {
  pumpOn = true;
  pumpStopAt = now + runMs;
  digitalWrite(PUMP_PIN, HIGH);
  digitalWrite(LED_PIN, HIGH);
  lastReason = reason;
  Serial.print("pump on for ");
  Serial.print(runMs / 1000);
  Serial.print(" s: ");
  Serial.println(reason);
}

void stopPump() {
  pumpOn = false;
  digitalWrite(PUMP_PIN, LOW);
  digitalWrite(LED_PIN, LOW);
  lastWatered = millis();
  hasWatered = true;
}

void decide(unsigned long now) {
  if (pumpOn) {
    return;
  }
  if (soilPercent >= DRY_PERCENT) {
    lastReason = "skip: soil is moist enough";
  } else if (tempC >= TOO_HOT_C) {
    lastReason = "skip: too hot, water later";
  } else if (light > SUNNY_RAW) {
    lastReason = "skip: bed is in sun";
  } else if (hasWatered && now - lastWatered < MIN_GAP_MS) {
    lastReason = "skip: watered in the last six hours";
  } else {
    startPump(now, WATER_MS, "soil dry, cool, shaded");
    return;
  }
}

void setup() {
  analogReadResolution(12);
  pinMode(PUMP_PIN, OUTPUT);
  pinMode(LED_PIN, OUTPUT);
  pinMode(MANUAL_PIN, INPUT_PULLUP);
  digitalWrite(PUMP_PIN, LOW);
  digitalWrite(LED_PIN, LOW);
  sensors.begin();
  Serial.begin(115200);
}

void loop() {
  unsigned long now = millis();

  if (manualPressed(now) && !pumpOn) {
    startPump(now, MANUAL_MS, "manual button");
  }
  if (pumpOn && now >= pumpStopAt) {
    stopPump();
  }

  if (now - lastRead >= READ_EVERY_MS) {
    lastRead = now;
    sensors.requestTemperatures();
    float reading = sensors.getTempCByIndex(0);
    if (reading > -100.0 && reading < 84.0) {
      tempC = reading;
    }
    soilPercent = readSoilPercent();
    light = analogRead(LIGHT_PIN);

    decide(now);

    Serial.print("soil ");
    Serial.print(soilPercent);
    Serial.print("%  temp ");
    Serial.print(tempC, 1);
    Serial.print(" C  light ");
    Serial.print(light);
    Serial.print("  ");
    Serial.println(lastReason);
  }
}
