// Two-zone watering timer on the WeAct Black Pill F411.
// Soil probes on PA0 (zone A) and PA1 (zone B). Pump LEDs on PB4 and PB5.
// A zone waters for 10 s when its soil is below 35 %, then waits 5 minutes.
// The button on PB12 selects the zone (a short press) and waters it by hand
// (a press held for one second). The OLED shows both zones on PB6 / PB7.
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const int SOIL_PIN[2] = {PA0, PA1};
const int PUMP_PIN[2] = {PB4, PB5};
const int WATER_BUTTON = PB12;

const int SOIL_DRY = 520;          // calibrate: raw reading in dry air
const int SOIL_WET = 260;          // calibrate: raw reading in water
const int DRY_PERCENT = 35;
const unsigned long WATER_MS = 10000;
const unsigned long COOLDOWN_MS = 300000;

Adafruit_SSD1306 display(128, 32, &Wire, -1);

bool pumping[2] = {false, false};
unsigned long pumpStart[2] = {0, 0};
unsigned long lastWater[2] = {0, 0};
bool everWatered[2] = {false, false};
int soil[2] = {0, 0};
int selected = 0;

bool lastButton = HIGH;
unsigned long pressStart = 0;
bool pressHandled = false;
unsigned long lastSense = 0;

int readSoil(int idx) {
  long sum = 0;
  for (int i = 0; i < 8; i++) {
    sum += analogRead(SOIL_PIN[idx]);
    delay(3);
  }
  int raw = sum / 8;
  return constrain(map(raw, SOIL_DRY, SOIL_WET, 0, 100), 0, 100);
}

void startPump(int z) {
  pumping[z] = true;
  pumpStart[z] = millis();
  lastWater[z] = millis();
  everWatered[z] = true;
  digitalWrite(PUMP_PIN[z], HIGH);
  Serial.print("zone ");
  Serial.print(z ? "B" : "A");
  Serial.println(" watering");
}

void draw() {
  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(1);
  for (int z = 0; z < 2; z++) {
    display.setCursor(0, z * 12);
    display.print(z == selected ? "> " : "  ");
    display.print(z ? "B " : "A ");
    display.print(soil[z]);
    display.print("% ");
    display.print(pumping[z] ? "WATERING" : "");
  }
  display.display();
}

void setup() {
  Serial.begin(115200);
  pinMode(WATER_BUTTON, INPUT_PULLUP);
  for (int z = 0; z < 2; z++) {
    pinMode(PUMP_PIN[z], OUTPUT);
  }
  Wire.begin();
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  soil[0] = readSoil(0);
  soil[1] = readSoil(1);
  draw();
}

void loop() {
  bool button = digitalRead(WATER_BUTTON);
  if (button == LOW && lastButton == HIGH) {
    pressStart = millis();
    pressHandled = false;
  }
  if (button == LOW && !pressHandled && millis() - pressStart >= 1000) {
    pressHandled = true;                    // long press: water the selected zone
    if (!pumping[selected]) startPump(selected);
  }
  if (button == HIGH && lastButton == LOW && !pressHandled) {
    selected = 1 - selected;                // short press: change zone
    pressHandled = true;
  }
  lastButton = button;

  for (int z = 0; z < 2; z++) {
    if (pumping[z] && millis() - pumpStart[z] >= WATER_MS) {
      pumping[z] = false;
      digitalWrite(PUMP_PIN[z], LOW);
    }
  }

  if (millis() - lastSense >= 2000) {
    lastSense = millis();
    for (int z = 0; z < 2; z++) {
      soil[z] = readSoil(z);
      bool cooled = !everWatered[z] || (millis() - lastWater[z] >= COOLDOWN_MS);
      if (!pumping[z] && cooled && soil[z] < DRY_PERCENT) {
        startPump(z);
      }
    }
    draw();
  }
  delay(20);
}
