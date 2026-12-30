// Blind controller with a schedule: DS1307 clock, 28BYJ-48 blind motor, LDR display, EEPROM-saved open and close hours.
// Wiring: LCD RS D12, E D11, D4 D5, D5 D4, D6 D3, D7 D2, RW GND_2, VSS GND_1, VDD 5V, A 220 Ohm to 5V, K GND_3; contrast pot
//         LDR L1 -> 5V, L2 -> A0, 10 kOhm from L2 to GND_1
//         DS1307 breakout 5V -> 5V, GND -> GND_1, SCL -> SCL, SDA -> SDA (CR1220 cell)
//         ULN2003A IN1-IN4 -> D6, D7, D8, D9, E -> GND_1, COM -> 5V; motor RED -> 5V, BLUE/PINK/YELLOW/ORANGE -> OUT1-OUT4
//         SET button leg 1a -> D10, UP button leg 1a -> D13, diagonal legs 2b -> GND_1
// Libraries: "RTClib", "LiquidCrystal"  (the stepper is driven by hand with a half-step table; EEPROM ships with the IDE)

#include <Wire.h>
#include <RTClib.h>
#include <LiquidCrystal.h>
#include <EEPROM.h>

RTC_DS1307 rtc;
LiquidCrystal lcd(12, 11, 5, 4, 3, 2);   // RS, E, D4, D5, D6, D7

const int MOTOR_PINS[4] = {6, 7, 8, 9};
const int HALF[8][4] = {{1,0,0,0},{1,1,0,0},{0,1,0,0},{0,1,1,0},{0,0,1,0},{0,0,1,1},{0,0,0,1},{1,0,0,1}};
const long TRAVEL = 1024;                // half a turn of the motor between fully open and fully closed; measure yours
int phase = 0;
long position = 0;                       // 0 = open, TRAVEL = closed
long target = 0;

const int SET_BUTTON = 10;
const int UP_BUTTON = 13;
const int LIGHT_PIN = A0;
const int EE_OPEN = 0;                   // byte: hour to open
const int EE_CLOSE = 1;                  // byte: hour to close
int openHour = 7;
int closeHour = 19;
int screen = 0;                          // 0 status, 1 open hour, 2 close hour
int lastActionHour = -1;
int lastActionDay = -1;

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

void stepBlind(int dir) {                // one half-step; dir +1 closes, -1 opens
  phase = (phase + dir + 8) % 8;
  for (int i = 0; i < 4; i++) digitalWrite(MOTOR_PINS[i], HALF[phase][i]);
  position += dir;
}

void releaseMotor() {
  for (int i = 0; i < 4; i++) digitalWrite(MOTOR_PINS[i], LOW);
}

void showScreen(DateTime now, int light) {
  lcd.clear();
  lcd.setCursor(0, 0);
  if (screen == 0) {
    lcd.print(now.hour());
    lcd.print(':');
    if (now.minute() < 10) lcd.print('0');
    lcd.print(now.minute());
    lcd.print(" light ");
    lcd.print(light);
    lcd.setCursor(0, 1);
    lcd.print("blind ");
    lcd.print((int)(100L * position / TRAVEL));
    lcd.print("% closed");
  } else if (screen == 1) {
    lcd.print("open at hour");
    lcd.setCursor(0, 1);
    lcd.print(openHour);
    lcd.print(":00  (UP +1)");
  } else {
    lcd.print("close at hour");
    lcd.setCursor(0, 1);
    lcd.print(closeHour);
    lcd.print(":00  (UP +1)");
  }
}

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 4; i++) pinMode(MOTOR_PINS[i], OUTPUT);
  pinMode(SET_BUTTON, INPUT_PULLUP);
  pinMode(UP_BUTTON, INPUT_PULLUP);
  lcd.begin(16, 2);
  if (!rtc.begin()) {
    lcd.print("No DS1307");
    while (true) {}
  }
  if (!rtc.isrunning()) rtc.adjust(DateTime(F(__DATE__), F(__TIME__)));
  byte o = EEPROM.read(EE_OPEN);
  byte c = EEPROM.read(EE_CLOSE);
  if (o < 24) openHour = o;              // a blank EEPROM reads 255, so the defaults stay
  if (c < 24) closeHour = c;
  lcd.print("Blind control");
  delay(800);
}

void loop() {
  if (pressed(SET_BUTTON)) screen = (screen + 1) % 3;
  if (pressed(UP_BUTTON)) {
    if (screen == 1) {
      openHour = (openHour + 1) % 24;
      EEPROM.write(EE_OPEN, openHour);
    } else if (screen == 2) {
      closeHour = (closeHour + 1) % 24;
      EEPROM.write(EE_CLOSE, closeHour);
    } else {
      target = (target == 0) ? TRAVEL : 0;  // manual toggle
    }
  }

  DateTime now = rtc.now();
  // Schedule: act once when the clock reaches each set hour, on each day.
  if (now.minute() == 0 && now.hour() != lastActionHour) {
    if (now.hour() == openHour) target = 0;
    if (now.hour() == closeHour) target = TRAVEL;
    lastActionHour = now.hour();
    lastActionDay = now.day();
  }
  if (now.minute() != 0) lastActionHour = -1;

  // Move one half-step toward the target each pass, so buttons stay responsive.
  if (position < target) {
    stepBlind(+1);
    delay(3);
  } else if (position > target) {
    stepBlind(-1);
    delay(3);
  } else {
    releaseMotor();
  }
  if (position < 0) position = 0;
  if (position > TRAVEL) position = TRAVEL;

  static unsigned long lastDraw = 0;
  if (millis() - lastDraw >= 400) {
    lastDraw = millis();
    showScreen(now, analogRead(LIGHT_PIN));
  }

  Serial.print(now.timestamp());
  Serial.print(" position ");
  Serial.print(position);
  Serial.print(" target ");
  Serial.println(target);
  delay(5);
}
