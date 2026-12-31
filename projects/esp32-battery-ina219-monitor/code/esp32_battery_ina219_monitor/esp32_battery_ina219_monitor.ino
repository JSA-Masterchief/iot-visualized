// 18650 cell monitor: INA219 on the cell's positive lead, LED load, OLED readout.
// Wiring: INA219 VIN -> 3V3, GND -> GND, SDA -> GPIO21, SCL -> GPIO22 (address 0x40)
//         cell + -> INA219 VIN+, INA219 VIN- -> 220 Ohm -> LED anode, LED cathode -> GND
//         cell - -> GND
//         OLED (I2C, 0x3C) VCC -> 3V3, GND -> GND, SDA -> GPIO21, SCL -> GPIO22
//         reset button one leg -> GPIO32, other leg -> GND (INPUT_PULLUP, press reads LOW)

#include <Wire.h>
#include <Adafruit_INA219.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const int RESET_PIN = 32;
const float LOW_V = 3.2;                 // stop using the cell below this
const float CELL_MIN_MAH = 3250.0;       // minimum capacity from the cell's datasheet
const unsigned long READ_MS = 500;
const unsigned long DRAW_MS = 250;
const unsigned long DEBOUNCE_MS = 30;

Adafruit_INA219 ina;
Adafruit_SSD1306 display(128, 64, &Wire, -1);

float busVolts = 0.0;
float milliAmps = 0.0;
float usedMah = 0.0;                     // charge drawn since the last reset
float minVolts = 99.0;
unsigned long lastRead = 0;
unsigned long lastDraw = 0;

bool lastRaw = false;
bool stable = false;
unsigned long changedAt = 0;

// True on the press edge of the reset button, after a debounce.
bool resetPressed(unsigned long now) {
  bool raw = (digitalRead(RESET_PIN) == LOW);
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

void drawScreen() {
  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(1);

  display.setCursor(0, 0);
  display.print("18650 cell monitor");

  display.setCursor(0, 12);
  display.print("Volts   ");
  display.print(busVolts, 2);
  display.print(" V");

  display.setCursor(0, 22);
  display.print("Current ");
  display.print(milliAmps, 1);
  display.print(" mA");

  display.setCursor(0, 32);
  display.print("Used    ");
  display.print(usedMah, 1);
  display.print(" mAh");

  display.setCursor(0, 42);
  if (milliAmps > 0.5) {
    float hours = (CELL_MIN_MAH - usedMah) / milliAmps;
    if (hours < 0) {
      hours = 0;
    }
    display.print("Left ~");
    display.print(hours, 1);
    display.print(" h");
  } else {
    display.print("Left: no load");
  }

  display.setCursor(0, 54);
  if (busVolts < LOW_V) {
    display.print("LOW: stop using cell");
  } else {
    display.print("Lowest ");
    display.print(minVolts, 2);
    display.print(" V");
  }
  display.display();
}

void setup() {
  pinMode(RESET_PIN, INPUT_PULLUP);
  Serial.begin(115200);
  if (!ina.begin()) {
    Serial.println("INA219 not found: check SDA, SCL and the 3V3 supply");
  }
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  display.clearDisplay();
  display.display();
}

void loop() {
  unsigned long now = millis();

  if (resetPressed(now)) {
    usedMah = 0.0;
    minVolts = 99.0;
    Serial.println("counts reset");
  }

  if (now - lastRead >= READ_MS) {
    float hours = (now - lastRead) / 3600000.0;
    lastRead = now;
    busVolts = ina.getBusVoltage_V();
    milliAmps = ina.getCurrent_mA();
    if (milliAmps < 0) {
      milliAmps = 0;                     // this board only sees the cell discharging
    }
    usedMah += milliAmps * hours;
    if (busVolts < minVolts) {
      minVolts = busVolts;
    }
    Serial.print("V ");
    Serial.print(busVolts, 3);
    Serial.print("  mA ");
    Serial.print(milliAmps, 2);
    Serial.print("  used mAh ");
    Serial.println(usedMah, 2);
  }

  if (now - lastDraw >= DRAW_MS) {
    lastDraw = now;
    drawScreen();
  }
}
