// Keypad door lock on an ESP32 DevKitM-1.
// Keypad rows GPIO13, 14, 27, 26; columns GPIO25, 33, 32.
// Servo latch on GPIO4 (5 V supply), buzzer GPIO23, green LED GPIO19,
// red LED GPIO18, door reed switch GPIO22 (closed = LOW).

#include <Keypad.h>
#include <Preferences.h>

const byte ROWS = 4;
const byte COLS = 3;
char keys[ROWS][COLS] = {
  {'1', '2', '3'},
  {'4', '5', '6'},
  {'7', '8', '9'},
  {'*', '0', '#'}
};
byte rowPins[ROWS] = {13, 14, 27, 26};
byte colPins[COLS] = {25, 33, 32};
Keypad keypad = Keypad(makeKeymap(keys), rowPins, colPins, ROWS, COLS);

const int SERVO_PIN = 4;
const int BUZZ_PIN = 23;
const int GREEN_PIN = 19;
const int RED_PIN = 18;
const int REED_PIN = 22;
const unsigned long OPEN_MS = 5000;        // stay unlocked at least this long
const unsigned long LOCKOUT_MS = 30000;    // after 3 wrong codes

enum Mode { NORMAL, CHANGE_OLD, CHANGE_NEW };
Mode mode = NORMAL;
Preferences prefs;
String code;
String buffer;
int wrongTries = 0;
bool locked = true;
unsigned long unlockedAt = 0;
unsigned long lockoutUntil = 0;

void setLatch(bool open) {
  int angle = open ? 90 : 0;
  int us = 500 + angle * 2000 / 180;          // 0.5 to 2.5 ms pulse
  ledcWrite(SERVO_PIN, (uint32_t)us * 65535UL / 20000UL);   // 50 Hz, 16-bit
}

void beep(int freq, int ms) {
  ledcWriteTone(BUZZ_PIN, freq);
  delay(ms);
  ledcWriteTone(BUZZ_PIN, 0);
}

void failFeedback() {
  for (int i = 0; i < 3; i++) {
    digitalWrite(RED_PIN, HIGH);
    beep(300, 120);
    digitalWrite(RED_PIN, LOW);
    delay(80);
  }
}

bool doorOpen() {
  return digitalRead(REED_PIN) == HIGH;      // magnet away: switch apart
}

void unlock() {
  locked = false;
  unlockedAt = millis();
  setLatch(true);
  digitalWrite(GREEN_PIN, HIGH);
  beep(2000, 120);
  Serial.println("Unlocked");
}

void lockUp() {
  locked = true;
  setLatch(false);
  digitalWrite(GREEN_PIN, LOW);
  Serial.println("Locked");
}

void wrongCode() {
  wrongTries++;
  failFeedback();
  buffer = "";
  if (wrongTries >= 3) {
    wrongTries = 0;
    lockoutUntil = millis() + LOCKOUT_MS;
    Serial.println("Too many wrong codes: keypad locked for 30 s");
  }
}

void submit() {
  if (mode == NORMAL) {
    if (buffer == code) {
      wrongTries = 0;
      unlock();
    } else {
      wrongCode();
    }
  } else if (mode == CHANGE_OLD) {
    if (buffer == code) {
      mode = CHANGE_NEW;
      beep(1500, 100);
      Serial.println("Type the new code, then #");
    } else {
      mode = NORMAL;
      wrongCode();
    }
    buffer = "";
  } else {                                    // CHANGE_NEW
    if (buffer.length() >= 4) {
      code = buffer;
      prefs.putString("code", code);
      beep(2500, 200);
      Serial.println("Code changed");
    } else {
      failFeedback();
    }
    buffer = "";
    mode = NORMAL;
  }
}

void handleKey(char k) {
  if (millis() < lockoutUntil) {
    beep(200, 60);
    return;
  }
  if (k == '*') {
    if (mode == NORMAL) {
      mode = CHANGE_OLD;
      buffer = "";
      Serial.println("Type the old code, then #");
    } else {
      mode = NORMAL;
      buffer = "";
    }
    beep(1200, 60);
    return;
  }
  if (k == '#') {
    submit();
    return;
  }
  if (buffer.length() < 8) {
    buffer += k;
    beep(900, 30);
  }
}

void setup() {
  Serial.begin(115200);
  pinMode(GREEN_PIN, OUTPUT);
  pinMode(RED_PIN, OUTPUT);
  pinMode(REED_PIN, INPUT_PULLUP);
  ledcAttach(SERVO_PIN, 50, 16);
  ledcAttach(BUZZ_PIN, 2000, 8);
  ledcWriteTone(BUZZ_PIN, 0);
  keypad.setDebounceTime(40);

  prefs.begin("lock", false);
  code = prefs.getString("code", "1234");
  lockUp();
  Serial.println("Keypad lock ready. Default code 1234.");
}

void loop() {
  char k = keypad.getKey();
  if (k) handleKey(k);

  // Re-lock after OPEN_MS, but only once the door is closed again.
  if (!locked && millis() - unlockedAt > OPEN_MS && !doorOpen()) {
    lockUp();
  }
  delay(10);
}
