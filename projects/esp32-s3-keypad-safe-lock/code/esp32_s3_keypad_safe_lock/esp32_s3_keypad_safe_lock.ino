// Keypad safe lock on an ESP32-S3.
// Keypad rows GPIO4-7, columns GPIO15-18. Servo signal GPIO1, buzzer GPIO2,
// green LED GPIO42, red LED GPIO41, OLED on I2C (SDA GPIO10, SCL GPIO9).
#include <Wire.h>
#include <Keypad.h>
#include <Preferences.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const int SERVO_PIN = 1;
const int BUZZ_PIN = 2;
const int GREEN_LED = 42;
const int RED_LED = 41;
const int SDA_PIN = 10;
const int SCL_PIN = 9;
const unsigned long OPEN_MS = 5000;      // time the latch stays open
const unsigned long LOCKOUT_MS = 10000;  // keypad lock after three wrong PINs

const byte ROWS = 4;
const byte COLS = 4;
char keyMap[ROWS][COLS] = {
  {'1', '2', '3', 'A'},
  {'4', '5', '6', 'B'},
  {'7', '8', '9', 'C'},
  {'*', '0', '#', 'D'}
};
byte rowPins[ROWS] = {4, 5, 6, 7};
byte colPins[COLS] = {15, 16, 17, 18};
Keypad keypad = Keypad(makeKeymap(keyMap), rowPins, colPins, ROWS, COLS);

Preferences prefs;
Adafruit_SSD1306 display(128, 32, &Wire, -1);

String secret;            // the saved PIN
String entry;             // digits typed so far
String newPin;            // first copy of a new PIN
int purpose = 0;          // 0 = unlock, 1 = old PIN for a change, 2 = new PIN, 3 = confirm new PIN
bool unlocked = false;
int wrongTries = 0;
unsigned long openedAt = 0;
unsigned long lockoutUntil = 0;

void servoAngle(int deg) {
  // 50 Hz servo: 500 to 2500 microseconds maps to 0 to 180 degrees.
  int us = map(deg, 0, 180, 500, 2500);
  ledcWrite(SERVO_PIN, (uint32_t)us * 65535UL / 20000UL);
}

void beep(int freq, int ms) {
  tone(BUZZ_PIN, freq, ms);
  delay(ms + 20);
}

void show(const char* top, const char* bottom) {
  display.clearDisplay();
  display.setCursor(0, 0);
  display.println(top);
  display.setCursor(0, 16);
  display.println(bottom);
  display.display();
}

void lockDoor() {
  servoAngle(0);
  unlocked = false;
  digitalWrite(GREEN_LED, LOW);
  digitalWrite(RED_LED, HIGH);
  show("LOCKED", "enter PIN then #");
}

void openDoor() {
  servoAngle(90);
  unlocked = true;
  openedAt = millis();
  digitalWrite(GREEN_LED, HIGH);
  digitalWrite(RED_LED, LOW);
  beep(1800, 120);
  show("UNLOCKED", "relocks in 5 s");
}

void wrongPin() {
  wrongTries++;
  digitalWrite(RED_LED, HIGH);
  beep(300, 400);
  if (wrongTries >= 3) {
    wrongTries = 0;
    lockoutUntil = millis() + LOCKOUT_MS;
    show("LOCKOUT", "wait 10 seconds");
  } else {
    show("WRONG PIN", "try again");
  }
}

void showEntry() {
  String stars;
  for (unsigned int i = 0; i < entry.length(); i++) stars += '*';
  show("PIN:", stars.c_str());
}

void submit() {
  if (entry.length() < 4) {
    show("too short", "need 4 digits");
    entry = "";
    return;
  }
  if (purpose == 0) {                        // unlock
    if (entry == secret) { wrongTries = 0; openDoor(); }
    else wrongPin();
  } else if (purpose == 1) {                 // old PIN for a change
    purpose = (entry == secret) ? 2 : 0;
    if (purpose == 2) show("CHANGE PIN", "type new PIN, #");
    else wrongPin();
  } else if (purpose == 2) {                 // new PIN, first copy
    newPin = entry;
    purpose = 3;
    show("CONFIRM NEW", "type it again, #");
  } else {                                   // confirm the new PIN
    if (entry == newPin) {
      secret = newPin;
      prefs.putString("pin", secret);
      show("PIN CHANGED", "saved to flash");
      beep(2000, 200);
    } else {
      show("no match", "PIN not changed");
    }
    purpose = 0;
  }
  entry = "";
}

void handleKey(char k) {
  if (lockoutUntil > millis()) return;       // keys are ignored during lockout
  if (unlocked && k != '*') return;          // nothing to type while open
  if (k == '*') {
    entry = "";
    purpose = 0;
    show("cleared", "");
    return;
  }
  if (k == 'C' && purpose == 0) {            // C starts a PIN change
    purpose = 1;
    entry = "";
    show("CHANGE PIN", "type old PIN, #");
    return;
  }
  if (k >= '0' && k <= '9') {
    if (entry.length() < 8) entry += k;
    beep(1000, 30);
    showEntry();
  } else if (k == '#') {
    submit();
  }
}

void setup() {
  Serial.begin(115200);
  pinMode(GREEN_LED, OUTPUT);
  pinMode(RED_LED, OUTPUT);
  ledcAttach(SERVO_PIN, 50, 16);
  Wire.begin(SDA_PIN, SCL_PIN);
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  display.setTextColor(SSD1306_WHITE);
  prefs.begin("lock", false);
  secret = prefs.getString("pin", "1234");   // factory PIN is 1234
  lockDoor();
}

void loop() {
  char k = keypad.getKey();
  if (k) handleKey(k);
  if (unlocked && millis() - openedAt > OPEN_MS) lockDoor();
  if (lockoutUntil != 0 && millis() > lockoutUntil) {
    lockoutUntil = 0;
    digitalWrite(RED_LED, HIGH);
    show("LOCKED", "enter PIN then #");
  }
}
