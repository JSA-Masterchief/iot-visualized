// Laser tape measure: a VL53L1X reads distance; the button sets the current distance as zero.
// Wiring: VL53L1X VIN -> 5V, GND -> GND_1, SCL -> SCL, SDA -> SDA (GPIO and XSHUT empty)
//         button leg 1a -> D6, diagonal leg 2b -> GND_1
//         LCD: RS D12, E D11, D4 D5, D5 D4, D6 D3, D7 D2, RW to GND, VSS GND_1, VDD 5V, A through 220 Ohm to 5V
// Libraries: "Adafruit VL53L1X", "LiquidCrystal"

#include <Wire.h>
#include <Adafruit_VL53L1X.h>
#include <LiquidCrystal.h>

Adafruit_VL53L1X vl53 = Adafruit_VL53L1X();
LiquidCrystal lcd(12, 11, 5, 4, 3, 2);   // RS, E, D4, D5, D6, D7

const int ZERO_BUTTON = 6;
int zeroMm = 0;                          // the distance that counts as zero

// Wait up to a second for a fresh reading. Returns -1 if none arrives.
int readMm() {
  unsigned long start = millis();
  while (millis() - start < 1000) {
    if (vl53.dataReady()) {
      int mm = vl53.distance();
      vl53.clearInterrupt();
      return mm;
    }
  }
  return -1;
}

void setup() {
  Serial.begin(9600);
  pinMode(ZERO_BUTTON, INPUT_PULLUP);    // pressed reads LOW
  lcd.begin(16, 2);
  if (!vl53.begin(0x29, &Wire)) {
    lcd.print("No VL53L1X");
    while (true) {}
  }
  vl53.startRanging();
  vl53.setTimingBudget(100);
  lcd.print("Tape measure");
  delay(800);
}

void loop() {
  if (digitalRead(ZERO_BUTTON) == LOW) {
    delay(30);                           // debounce
    if (digitalRead(ZERO_BUTTON) == LOW) {
      int now = readMm();
      if (now > 0) zeroMm = now;
      while (digitalRead(ZERO_BUTTON) == LOW) {}   // wait for release
    }
  }

  int mm = readMm();
  lcd.clear();
  if (mm < 0) {
    lcd.print("no reading");
  } else {
    float cm = (mm - zeroMm) / 10.0;
    lcd.print(cm, 1);
    lcd.print(" cm");
    lcd.setCursor(0, 1);
    lcd.print("sensor ");
    lcd.print(mm / 10.0, 1);
    lcd.print(" cm");
    Serial.println(cm, 1);
  }
  delay(200);
}
