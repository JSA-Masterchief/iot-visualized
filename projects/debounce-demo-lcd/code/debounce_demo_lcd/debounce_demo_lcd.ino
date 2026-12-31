// Button bounce, seen on an LCD: a raw count next to a debounced count.
// Wiring: button one leg -> D2, diagonal leg -> GND_1 (INPUT_PULLUP, press reads LOW)
//         LED anode through 220 Ohm -> D8, cathode -> GND_2 (follows the debounced button)
//         LCD (I2C, 0x27) VCC -> 5V, GND -> GND_2, SDA -> SDA, SCL -> SCL

#include <Wire.h>
#include <LiquidCrystal_I2C.h>

const int BUTTON_PIN = 2;
const int LED_PIN = 8;
const unsigned long DEBOUNCE_MS = 25;   // the level must stay steady this long

LiquidCrystal_I2C lcd(0x27, 16, 2);

int lastRaw = HIGH;          // the pin level on the last loop
int stableLevel = HIGH;      // the level the code believes in
unsigned long lastRawChange = 0;
long rawPresses = 0;         // every time the raw pin goes LOW
long cleanPresses = 0;       // only presses that survived the debounce
bool needsShow = true;

void showCounts() {
  lcd.setCursor(0, 0);
  lcd.print("Raw:       ");
  lcd.setCursor(5, 0);
  lcd.print(rawPresses);
  lcd.setCursor(0, 1);
  lcd.print("Debounced: ");
  lcd.print(cleanPresses);
  lcd.print("        ");
}

void setup() {
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  pinMode(LED_PIN, OUTPUT);
  lcd.init();
  lcd.backlight();
  lastRawChange = millis();
  showCounts();
}

void loop() {
  unsigned long now = millis();
  int raw = digitalRead(BUTTON_PIN);

  // The raw count takes every press at once, bounces included.
  if (raw != lastRaw) {
    lastRaw = raw;
    lastRawChange = now;
    if (raw == LOW) {
      rawPresses++;
      needsShow = true;
    }
  }

  // The debounced level changes only after the raw level has held still for DEBOUNCE_MS.
  if (raw != stableLevel && now - lastRawChange >= DEBOUNCE_MS) {
    stableLevel = raw;
    if (stableLevel == LOW) {
      cleanPresses++;
      needsShow = true;
    }
    digitalWrite(LED_PIN, stableLevel == LOW ? HIGH : LOW);
  }

  if (needsShow) {
    needsShow = false;
    showCounts();
  }
}
