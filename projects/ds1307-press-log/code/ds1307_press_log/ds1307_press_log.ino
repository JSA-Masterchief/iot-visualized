// Button press time log: a DS1307 RTC stamps each press of the button on the LCD.
// Wiring: RTC VCC -> 5V, GND -> GND_1, SDA -> SDA, SCL -> SCL (CR1225 cell in the module)
//         button leg 1a -> D6, diagonal leg 2b -> GND_1
//         LCD: RS D12, E D11, D4 D5, D5 D4, D6 D3, D7 D2, RW to GND, VSS GND_1, VDD 5V, A through 220 Ohm to 5V
// Libraries: "RTClib", "LiquidCrystal"

#include <Wire.h>
#include <RTClib.h>
#include <LiquidCrystal.h>

RTC_DS1307 rtc;
LiquidCrystal lcd(12, 11, 5, 4, 3, 2);   // RS, E, D4, D5, D6, D7

const int BUTTON_PIN = 6;
int presses = 0;
bool lastState = HIGH;

void printTwoDigits(int v) {
  if (v < 10) lcd.print('0');
  lcd.print(v);
}

void setup() {
  Serial.begin(9600);
  pinMode(BUTTON_PIN, INPUT_PULLUP);      // pressed reads LOW
  lcd.begin(16, 2);
  if (!rtc.begin()) {
    lcd.print("No DS1307");
    while (true) {}
  }
  if (!rtc.isrunning()) {
    rtc.adjust(DateTime(F(__DATE__), F(__TIME__)));   // set to this upload's time
  }
  lcd.print("Press to log");
}

void loop() {
  bool state = digitalRead(BUTTON_PIN);
  if (lastState == HIGH && state == LOW) {  // a new press
    delay(30);                              // debounce
    presses++;
    DateTime now = rtc.now();

    lcd.clear();
    lcd.print("Press ");
    lcd.print(presses);
    lcd.setCursor(0, 1);
    printTwoDigits(now.hour());
    lcd.print(':');
    printTwoDigits(now.minute());
    lcd.print(':');
    printTwoDigits(now.second());

    Serial.print("press ");
    Serial.print(presses);
    Serial.print(" at ");
    Serial.print(now.timestamp());
    Serial.println();
  }
  lastState = state;
  delay(10);
}
