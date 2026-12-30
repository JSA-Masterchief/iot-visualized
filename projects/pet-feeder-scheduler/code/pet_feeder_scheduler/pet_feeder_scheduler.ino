// Pet feeder: DS1307 schedule for two meals a day; a servo flap dispenses; EEPROM-saved meal hours; UP feeds now.
// Wiring: LCD RS D12, E D11, D4 D5, D5 D4, D6 D3, D7 D2, RW GND_2, VSS GND_1, VDD 5V, A 220 Ohm to 5V, K GND_3; contrast pot
//         DS1307 breakout 5V -> 5V, GND -> GND_1, SCL -> SCL, SDA -> SDA (CR1220 cell)
//         servo red -> 5V, brown -> GND_1, orange SIG -> D9
//         Grove buzzer VCC -> 5V, GND -> GND_2, SIG -> D8
//         SET button leg 1a -> D6, UP button leg 1a -> D7, diagonal legs 2b -> GND_1
// Libraries: "RTClib", "Servo", "LiquidCrystal"  (EEPROM ships with the IDE)

#include <Wire.h>
#include <RTClib.h>
#include <Servo.h>
#include <LiquidCrystal.h>
#include <EEPROM.h>

RTC_DS1307 rtc;
Servo hatch;
LiquidCrystal lcd(12, 11, 5, 4, 3, 2);   // RS, E, D4, D5, D6, D7
const int SET_BUTTON = 6;
const int UP_BUTTON = 7;
const int BUZZ_PIN = 8;
const int HATCH_PIN = 9;
const int EE_MEAL1 = 0;
const int EE_MEAL2 = 1;
const unsigned long MIN_GAP_MS = 60000; // never dispense twice within a minute
int meal[2] = {7, 18};
int screen = 0;                          // 0 status, 1 meal 1 hour, 2 meal 2 hour
int meals = 0;
int lastMealHour = -1;
unsigned long lastDispense = 0;
bool everDispensed = false;

bool pressed(int pin) {
  if (digitalRead(pin) == LOW) {
    delay(30);
    if (digitalRead(pin) == LOW) {
      while (digitalRead(pin) == LOW) {}
      return true;
    }
  }
  return false;
}

void printTwo(int v) {
  if (v < 10) lcd.print('0');
  lcd.print(v);
}

void chirp() {
  for (int i = 0; i < 3; i++) {
    digitalWrite(BUZZ_PIN, HIGH);
    delay(90);
    digitalWrite(BUZZ_PIN, LOW);
    delay(90);
  }
}

void dispense(DateTime now, const char* why) {
  if (everDispensed && millis() - lastDispense < MIN_GAP_MS) return;
  chirp();
  for (int a = 0; a <= 90; a += 10) {    // open the flap
    hatch.write(a);
    delay(40);
  }
  delay(400);
  for (int a = 90; a >= 0; a -= 10) {    // close it again
    hatch.write(a);
    delay(40);
  }
  meals++;
  lastDispense = millis();
  everDispensed = true;
  Serial.print(now.timestamp());
  Serial.print(" dispensed (");
  Serial.print(why);
  Serial.print(") total ");
  Serial.println(meals);
}

void showScreen(DateTime now) {
  lcd.clear();
  lcd.setCursor(0, 0);
  if (screen == 0) {
    printTwo(now.hour());
    lcd.print(':');
    printTwo(now.minute());
    lcd.print("  meals ");
    lcd.print(meals);
    lcd.setCursor(0, 1);
    lcd.print("meals at ");
    printTwo(meal[0]);
    lcd.print(" ");
    printTwo(meal[1]);
    lcd.print("  UP feeds");
  } else if (screen == 1) {
    lcd.print("meal 1 hour");
    lcd.setCursor(0, 1);
    printTwo(meal[0]);
    lcd.print(":00   UP +1");
  } else {
    lcd.print("meal 2 hour");
    lcd.setCursor(0, 1);
    printTwo(meal[1]);
    lcd.print(":00   UP +1");
  }
}

void setup() {
  Serial.begin(9600);
  pinMode(SET_BUTTON, INPUT_PULLUP);
  pinMode(UP_BUTTON, INPUT_PULLUP);
  pinMode(BUZZ_PIN, OUTPUT);
  lcd.begin(16, 2);
  Wire.begin();
  if (!rtc.begin()) {
    lcd.print("No DS1307");
    while (true) {}
  }
  if (!rtc.isrunning()) rtc.adjust(DateTime(F(__DATE__), F(__TIME__)));
  hatch.attach(HATCH_PIN);
  hatch.write(0);
  byte a = EEPROM.read(EE_MEAL1);
  byte b = EEPROM.read(EE_MEAL2);
  if (a < 24) meal[0] = a;
  if (b < 24) meal[1] = b;
  lcd.print("Pet feeder");
  delay(800);
}

void loop() {
  DateTime now = rtc.now();

  if (pressed(SET_BUTTON)) screen = (screen + 1) % 3;
  if (pressed(UP_BUTTON)) {
    if (screen == 0) {
      dispense(now, "hand");
    } else if (screen == 1) {
      meal[0] = (meal[0] + 1) % 24;
      EEPROM.write(EE_MEAL1, meal[0]);
    } else {
      meal[1] = (meal[1] + 1) % 24;
      EEPROM.write(EE_MEAL2, meal[1]);
    }
  }

  // Scheduled meals: once for each set hour, on the hour.
  if (now.minute() == 0 && (now.hour() == meal[0] || now.hour() == meal[1]) && now.hour() != lastMealHour) {
    lastMealHour = now.hour();
    dispense(now, "schedule");
  }
  if (now.minute() != 0) lastMealHour = -1;

  showScreen(now);
  delay(200);
}
