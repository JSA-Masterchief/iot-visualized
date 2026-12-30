// Home alarm with keypad arming: type the code then # to arm or disarm. Door and motion trigger a 15 s entry delay.
// Wiring: LCD RS D12, E D11, D4 D5, D5 D4, D6 D3, D7 D2, RW GND_2, VSS GND_1, VDD 5V, A 220 Ohm to 5V, K GND_3; contrast pot
//         PIR VCC -> 5V, GND -> GND_2, SIG -> D6
//         magnetic switch VCC -> 5V, GND -> GND_2, SIG -> D7 (LOW = door open)
//         siren (Grove buzzer) VCC -> 5V, GND -> GND_2, SIG -> D8
//         armed LED anode -> D9 through 220 Ohm, cathode -> GND_2
//         Qwiic keypad 3V3 -> 3V3, GND -> GND_1, SDA -> SDA, SCL -> SCL
// Libraries: "SparkFun Qwiic Keypad Arduino Library", "LiquidCrystal"

#include <Wire.h>
#include <SparkFun_Qwiic_Keypad_Arduino_Library.h>
#include <LiquidCrystal.h>
#include <string.h>

KEYPAD keypad;
LiquidCrystal lcd(12, 11, 5, 4, 3, 2);   // RS, E, D4, D5, D6, D7

const int PIR_PIN = 6;
const int DOOR_PIN = 7;
const int SIREN_PIN = 8;
const int ARMED_LED = 9;
const char CODE[] = "1234";              // change this to your own four digits
const unsigned long EXIT_MS = 10000;     // time to leave after arming
const unsigned long ENTRY_MS = 15000;    // time to type the code after an alarm trigger
const unsigned long LOCKOUT_MS = 30000;

enum State { DISARMED, ARMING, ARMED, ENTRY, ALARM, LOCKOUT };
State state = DISARMED;
unsigned long stateSince = 0;
int wrongTries = 0;
char typed[5] = "";
int typedLen = 0;
unsigned long lastBeep = 0;

void setState(State s) {
  state = s;
  stateSince = millis();
}

void showLines(const char* top, const char* bottom) {
  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print(top);
  lcd.setCursor(0, 1);
  lcd.print(bottom);
}

void beepShort() {
  digitalWrite(SIREN_PIN, HIGH);
  delay(120);
  digitalWrite(SIREN_PIN, LOW);
}

void handleKey(char k) {
  if (k == '*') {                        // clear what was typed
    typedLen = 0;
    typed[0] = 0;
    return;
  }
  if (k == '#') {
    if (state == LOCKOUT) return;
    bool correct = typedLen == 4 && strncmp(typed, CODE, 4) == 0;
    if (correct) {
      wrongTries = 0;
      if (state == DISARMED) {
        setState(ARMING);
      } else {
        setState(DISARMED);
        digitalWrite(SIREN_PIN, LOW);
      }
    } else {
      wrongTries++;
      beepShort();
      if (wrongTries >= 3) {
        wrongTries = 0;
        setState(LOCKOUT);
      }
    }
    typedLen = 0;
    typed[0] = 0;
    return;
  }
  if (k >= '0' && k <= '9' && typedLen < 4) {
    typed[typedLen++] = k;
    typed[typedLen] = 0;
  }
}

void showMasked() {
  char masked[17] = "";
  for (int i = 0; i < typedLen; i++) masked[i] = '*';
  masked[typedLen] = 0;
  showLines(state == DISARMED ? "DISARMED" : "ARMED", masked);
}

void setup() {
  Serial.begin(9600);
  pinMode(PIR_PIN, INPUT);
  pinMode(DOOR_PIN, INPUT);
  pinMode(SIREN_PIN, OUTPUT);
  pinMode(ARMED_LED, OUTPUT);
  lcd.begin(16, 2);
  Wire.begin();
  if (!keypad.begin()) {
    lcd.print("No keypad");
    while (true) {}
  }
  setState(DISARMED);
  showLines("Home alarm", "type code, #");
}

void loop() {
  uint8_t key = keypad.getButton();
  if (key) handleKey((char)key);

  bool motion = digitalRead(PIR_PIN) == HIGH;
  bool doorOpen = digitalRead(DOOR_PIN) == LOW;
  unsigned long elapsed = millis() - stateSince;

  switch (state) {
    case DISARMED:
      showMasked();
      break;
    case ARMING:
      showLines("ARMING...", "leave now");
      if (elapsed > EXIT_MS) setState(ARMED);
      break;
    case ARMED:
      showLines("ARMED", "");
      if (motion || doorOpen) setState(ENTRY);
      break;
    case ENTRY:
      if (millis() - lastBeep >= 1000) {
        lastBeep = millis();
        beepShort();
      }
      showLines("ENTER CODE", "then #");
      if (elapsed > ENTRY_MS) setState(ALARM);
      break;
    case ALARM:
      digitalWrite(SIREN_PIN, (millis() / 300) % 2 ? HIGH : LOW);
      showLines("!! ALARM !!", "enter code");
      break;
    case LOCKOUT:
      digitalWrite(SIREN_PIN, LOW);
      showLines("LOCKED OUT", "wait 30 s");
      if (elapsed > LOCKOUT_MS) setState(DISARMED);
      break;
  }

  digitalWrite(ARMED_LED, (state == ARMED || state == ENTRY || state == ALARM) ? HIGH : LOW);
  if (state != ALARM && state != ENTRY) {
    digitalWrite(SIREN_PIN, LOW);          // the siren is only on during ALARM and the entry beeps
  }
  delay(50);
}
