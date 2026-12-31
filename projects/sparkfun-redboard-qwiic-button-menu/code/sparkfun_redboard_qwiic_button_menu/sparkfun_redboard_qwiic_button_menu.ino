// Button menu on the SparkFun RedBoard Qwiic.
// A 16 x 2 RGB LCD (I2C) steps through three screens: MENU, SERVO (the pot
// on A0 sets the servo angle on D9) and READINGS (the raw A0 value).
// A short press on the button (D2) moves to the next screen. A press held
// for one second jumps back to MENU. The buzzer on D8 clicks on every press.
#include <Wire.h>
#include <DFRobot_RGBLCD1602.h>
#include <Servo.h>

const int BUTTON_PIN = 2;
const int POT_PIN = A0;
const int BUZZER_PIN = 8;
const int SERVO_PIN = 9;

DFRobot_RGBLCD1602 lcd(16, 2);
Servo arm;

enum Screen { MENU, SERVO_SCREEN, READINGS };
Screen screen = MENU;
bool wasPressed = false;
unsigned long pressStart = 0;
int lastAngle = -1;
int lastRaw = -1;

void setScreenColour() {
  if (screen == MENU) lcd.setRGB(0, 0, 255);
  else if (screen == SERVO_SCREEN) lcd.setRGB(0, 255, 0);
  else lcd.setRGB(255, 120, 0);
}

void showScreen() {
  lcd.clear();
  lcd.setCursor(0, 0);
  if (screen == MENU) {
    lcd.print("MENU");
    lcd.setCursor(0, 1);
    lcd.print("press to start");
  } else if (screen == SERVO_SCREEN) {
    lcd.print("SERVO");
  } else {
    lcd.print("READINGS");
  }
  lastAngle = -1;
  lastRaw = -1;
  setScreenColour();
}

void setup() {
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  pinMode(BUZZER_PIN, OUTPUT);
  arm.attach(SERVO_PIN);
  lcd.init();
  showScreen();
}

void loop() {
  bool pressed = (digitalRead(BUTTON_PIN) == LOW);
  if (pressed && !wasPressed) {
    pressStart = millis();
  }
  if (!pressed && wasPressed) {
    tone(BUZZER_PIN, 2000, 30);
    if (millis() - pressStart > 1000) {
      screen = MENU;                          // long press: back to the menu
    } else {
      screen = (Screen)((screen + 1) % 3);    // short press: next screen
    }
    showScreen();
  }
  wasPressed = pressed;

  if (screen == SERVO_SCREEN) {
    int angle = map(analogRead(POT_PIN), 0, 1023, 0, 180);
    if (angle != lastAngle) {
      arm.write(angle);
      lastAngle = angle;
      lcd.setCursor(0, 1);
      lcd.print("angle ");
      lcd.print(angle);
      lcd.print("   ");
    }
  } else if (screen == READINGS) {
    int raw = analogRead(POT_PIN);
    if (raw != lastRaw) {
      lastRaw = raw;
      lcd.setCursor(0, 1);
      lcd.print("A0 ");
      lcd.print(raw);
      lcd.print("    ");
    }
  }
  delay(50);
}
