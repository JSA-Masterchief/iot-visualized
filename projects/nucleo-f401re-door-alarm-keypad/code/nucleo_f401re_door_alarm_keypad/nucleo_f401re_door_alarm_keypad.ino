// Door alarm with a keypad on the Nucleo-64 F401RE.
// States: DISARMED -> EXIT (5 s to leave) -> ARMED -> ENTRY (15 s to
// type the code) -> ALARM. The code is 1234 followed by #.
// '*' clears the typed digits. 'A' arms the alarm from DISARMED.
#include <string.h>
#include <Keypad.h>

const byte PIR_PIN = 2;
const byte SIREN_PIN = 9;
const byte ARMED_LED = 12;
const byte ALARM_LED = 14;

const byte ROW_PINS[4] = {3, 4, 5, 6};
const byte COL_PINS[4] = {7, 8, 10, 11};
const char KEYS[4][4] = {
  {'1', '2', '3', 'A'},
  {'4', '5', '6', 'B'},
  {'7', '8', '9', 'C'},
  {'*', '0', '#', 'D'}
};
Keypad pad = Keypad(makeKeymap(KEYS), (byte *)ROW_PINS, (byte *)COL_PINS, 4, 4);

const char CODE[] = "1234";
const unsigned long EXIT_MS = 5000;
const unsigned long ENTRY_MS = 15000;

enum AlarmState { DISARMED, EXIT_DELAY, ARMED, ENTRY, ALARM_ON };
AlarmState state = DISARMED;
unsigned long stateStart = 0;
unsigned long lastBeep = 0;
bool blinkOn = false;

char typed[8];
byte typedLen = 0;

void setState(AlarmState s) {
  state = s;
  stateStart = millis();
  Serial.print("state ");
  Serial.println(s);
}

void checkCode() {
  typed[typedLen] = '\0';
  bool match = (strcmp(typed, CODE) == 0);
  if (match) {
    digitalWrite(ALARM_LED, LOW);
    noTone(SIREN_PIN);
    setState(DISARMED);
    Serial.println("disarmed");
  } else {
    tone(SIREN_PIN, 400, 300);
    Serial.println("wrong code");
  }
  typedLen = 0;
}

void handleKey(char k) {
  if (k == '*') {
    typedLen = 0;
  } else if (k == '#') {
    checkCode();
  } else if (k == 'A' && state == DISARMED) {
    setState(EXIT_DELAY);
  } else if (k >= '0' && k <= '9' && typedLen < 6) {
    typed[typedLen++] = k;
  }
}

void setup() {
  Serial.begin(115200);
  pinMode(PIR_PIN, INPUT);
  pinMode(SIREN_PIN, OUTPUT);
  pinMode(ARMED_LED, OUTPUT);
  pinMode(ALARM_LED, OUTPUT);
  Serial.println("door alarm ready");
}

void loop() {
  char k = pad.getKey();
  if (k) handleKey(k);

  unsigned long now = millis();
  unsigned long age = now - stateStart;

  switch (state) {
    case DISARMED:
      digitalWrite(ARMED_LED, LOW);
      break;

    case EXIT_DELAY:
      if (now - lastBeep >= 500) {          // blink while leaving
        lastBeep = now;
        blinkOn = !blinkOn;
        digitalWrite(ARMED_LED, blinkOn);
      }
      if (age >= EXIT_MS) setState(ARMED);
      break;

    case ARMED:
      digitalWrite(ARMED_LED, HIGH);
      if (digitalRead(PIR_PIN) == HIGH) setState(ENTRY);
      break;

    case ENTRY:
      if (now - lastBeep >= 1000) {         // slow warning beep
        lastBeep = now;
        tone(SIREN_PIN, 1000, 150);
      }
      if (age >= ENTRY_MS) {
        setState(ALARM_ON);
        digitalWrite(ALARM_LED, HIGH);
      }
      break;

    case ALARM_ON:
      if (now - lastBeep >= 600) {          // siren pulses
        lastBeep = now;
        blinkOn = !blinkOn;
        if (blinkOn) tone(SIREN_PIN, 2200, 500);
      }
      break;
  }
}
