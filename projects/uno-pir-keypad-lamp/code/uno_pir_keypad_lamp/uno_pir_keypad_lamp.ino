// Motion lamp with a keypad: PIR on D2, relay for the lamp on D10, keypad rows D3..D6, columns D7..D9,
// buzzer D12, 16x2 LCD on I2C (0x27).
// Keys: 1-9 then # sets the timeout in minutes; * cycles AUTO, ON, OFF.

#include <Wire.h>
#include <Keypad.h>
#include <LiquidCrystal_I2C.h>

LiquidCrystal_I2C lcd(0x27, 16, 2);

const byte ROWS = 4;
const byte COLS = 3;
char keys[ROWS][COLS] = {
  {'1', '2', '3'},
  {'4', '5', '6'},
  {'7', '8', '9'},
  {'*', '0', '#'}
};
byte rowPins[ROWS] = {3, 4, 5, 6};
byte colPins[COLS] = {7, 8, 9};
Keypad pad = Keypad(makeKeymap(keys), rowPins, colPins, ROWS, COLS);

const int PIN_PIR = 2;
const int PIN_RELAY = 10;
const int PIN_BUZZ = 12;

const int DEFAULT_MINUTES = 3;
enum Mode { AUTO, FORCE_ON, FORCE_OFF };
Mode mode = AUTO;

unsigned long timeoutMs = DEFAULT_MINUTES * 60000UL;
unsigned long lastMotionMs = 0;
bool motionSeenBefore = false;
int entry = 0;                 // digits typed before #
bool lampOn = false;
unsigned long lastScreenMs = 0;
unsigned long beepUntilMs = 0;

void beep(int ms) {
  digitalWrite(PIN_BUZZ, HIGH);
  beepUntilMs = millis() + ms;
}

void handleKey(char k) {
  beep(40);
  if (k >= '1' && k <= '9') {
    entry = k - '0';
  } else if (k == '#') {
    if (entry >= 1) {
      timeoutMs = entry * 60000UL;
      lcdNote("timeout set");
    }
    entry = 0;
  } else if (k == '*') {
    mode = (Mode)((mode + 1) % 3);
    entry = 0;
  }
}

void lcdNote(const char *text) {
  lcd.setCursor(0, 1);
  lcd.print(text);
  lcd.print("                ");
}

void updateLamp() {
  unsigned long now = millis();
  bool motion = digitalRead(PIN_PIR) == HIGH;
  if (motion) {
    lastMotionMs = now;
    motionSeenBefore = true;
  }

  bool autoOn = motionSeenBefore && (now - lastMotionMs < timeoutMs);
  if (mode == FORCE_ON) {
    lampOn = true;
  } else if (mode == FORCE_OFF) {
    lampOn = false;
  } else {
    lampOn = autoOn;
  }
  digitalWrite(PIN_RELAY, lampOn ? HIGH : LOW);
}

void drawScreen() {
  unsigned long now = millis();
  lcd.setCursor(0, 0);
  if (mode == FORCE_ON) {
    lcd.print("MODE ON         ");
  } else if (mode == FORCE_OFF) {
    lcd.print("MODE OFF        ");
  } else {
    lcd.print("MODE AUTO       ");
  }

  if (entry > 0) {
    lcdNote("type # to set min");
    lcd.setCursor(12, 1);
    lcd.print(entry);
    lcd.print(" ");
  } else if (mode == AUTO && lampOn) {
    unsigned long left = (lastMotionMs + timeoutMs - now) / 1000;
    lcd.setCursor(0, 1);
    lcd.print("left ");
    lcd.print(left);
    lcd.print("s            ");
  } else {
    lcd.setCursor(0, 1);
    lcd.print("timeout ");
    lcd.print(timeoutMs / 60000UL);
    lcd.print(" min    ");
  }
}

void setup() {
  pinMode(PIN_PIR, INPUT);
  pinMode(PIN_RELAY, OUTPUT);
  pinMode(PIN_BUZZ, OUTPUT);
  digitalWrite(PIN_RELAY, LOW);
  digitalWrite(PIN_BUZZ, LOW);

  lcd.init();
  lcd.backlight();
  lcd.print("Motion lamp");
  lcd.setCursor(0, 1);
  lcd.print("warming PIR...");
  delay(20000);                 // the PIR needs time to settle after power-up
  lcd.clear();
}

void loop() {
  char k = pad.getKey();
  if (k) handleKey(k);

  if (beepUntilMs && millis() > beepUntilMs) {
    digitalWrite(PIN_BUZZ, LOW);
    beepUntilMs = 0;
  }

  updateLamp();

  if (millis() - lastScreenMs > 250) {
    lastScreenMs = millis();
    drawScreen();
  }
  delay(10);
}
