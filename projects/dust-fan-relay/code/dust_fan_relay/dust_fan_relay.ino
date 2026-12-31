// Dust level fan: GP2Y1014AU dust sensor (OUT A0, ILED D2), relay on D8 for the fan, LED D13.
// 16x2 LCD on the I2C bus at 0x27.

#include <Wire.h>
#include <LiquidCrystal_I2C.h>

LiquidCrystal_I2C lcd(0x27, 16, 2);

const int PIN_DUST = A0;
const int PIN_ILED = 2;
const int PIN_RELAY = 8;
const int PIN_LED = 13;

const int ON_LEVEL = 230;      // raw reading (0 to 1023) that switches the fan on
const int OFF_LEVEL = 190;     // raw reading that switches it off again (lower, so it does not flicker)

bool fanOn = false;
int smoothed = 0;
unsigned long lastReadMs = 0;
unsigned long lastPrintMs = 0;

// One pulse of the sensor's LED, then a sample while the LED is lit.
int readDust() {
  digitalWrite(PIN_ILED, HIGH);
  delayMicroseconds(280);
  int value = analogRead(PIN_DUST);
  delayMicroseconds(40);
  digitalWrite(PIN_ILED, LOW);
  delayMicroseconds(9680);       // the full cycle is 10 ms
  return value;
}

void setup() {
  pinMode(PIN_ILED, OUTPUT);
  pinMode(PIN_RELAY, OUTPUT);
  pinMode(PIN_LED, OUTPUT);
  digitalWrite(PIN_ILED, LOW);
  digitalWrite(PIN_RELAY, LOW);
  digitalWrite(PIN_LED, LOW);

  Serial.begin(9600);
  lcd.init();
  lcd.backlight();
  lcd.print("Dust fan ready");
  delay(1000);
  lcd.clear();

  // Seed the average with a few readings so it starts from the real air level.
  long sum = 0;
  for (int i = 0; i < 20; i++) sum += readDust();
  smoothed = sum / 20;
}

void loop() {
  // A smoothed value: each new reading moves the average by one eighth of the difference.
  int raw = readDust();
  smoothed = smoothed + (raw - smoothed) / 8;

  if (!fanOn && smoothed >= ON_LEVEL) fanOn = true;
  if (fanOn && smoothed <= OFF_LEVEL) fanOn = false;

  digitalWrite(PIN_RELAY, fanOn ? HIGH : LOW);
  digitalWrite(PIN_LED, fanOn ? HIGH : LOW);

  if (millis() - lastPrintMs > 500) {
    lastPrintMs = millis();
    lcd.setCursor(0, 0);
    lcd.print("DUST ");
    lcd.print(smoothed);
    lcd.print("     ");
    lcd.setCursor(0, 1);
    lcd.print(fanOn ? "FAN ON         " : "FAN OFF        ");
    Serial.println(smoothed);
  }
}
