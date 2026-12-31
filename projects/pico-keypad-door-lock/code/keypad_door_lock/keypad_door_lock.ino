// Keypad door lock on the Pico. A 4x4 keypad, a 128x32 OLED on I2C0 and a relay
// that drives the door strike. '#' submits a code, '*' starts the change-code menu.
// Wiring: keypad rows GP6-GP9, columns GP10-GP13. OLED SDA GP4, SCL GP5.
// Relay input GP14, buzzer GP15, green LED GP16.
#include <string.h>
#include <Wire.h>
#include <Keypad.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const byte ROWS = 4;
const byte COLS = 4;
char keys[ROWS][COLS] = {
  {'1', '2', '3', 'A'},
  {'4', '5', '6', 'B'},
  {'7', '8', '9', 'C'},
  {'*', '0', '#', 'D'}
};
byte rowPins[ROWS] = {6, 7, 8, 9};
byte colPins[COLS] = {10, 11, 12, 13};
Keypad keypad = Keypad(makeKeymap(keys), rowPins, colPins, ROWS, COLS);

Adafruit_SSD1306 display(128, 32, &Wire, -1);

const int RELAY_PIN = 14;
const int BUZZER_PIN = 15;
const int LED_PIN = 16;
const unsigned long OPEN_MS = 3000;
const unsigned long LOCKOUT_MS = 10000;
const byte MAX_WRONG = 3;

char code[5] = "1234";
char entry[5];
byte entryLen = 0;
byte wrong = 0;
unsigned long lockedUntil = 0;
enum Mode { LOCKED, CHANGE_OLD, CHANGE_NEW1, CHANGE_NEW2 };
Mode mode = LOCKED;
char newCode[5];

void show(const char* top, const char* bottom) {
  display.clearDisplay();
  display.setTextSize(1);
  display.setTextColor(SSD1306_WHITE);
  display.setCursor(0, 0);
  display.println(top);
  display.setCursor(0, 16);
  display.println(bottom);
  display.display();
}

void beep(int ms) {
  digitalWrite(BUZZER_PIN, HIGH);
  delay(ms);
  digitalWrite(BUZZER_PIN, LOW);
}

void showEntry(const char* label) {
  char line[12];
  byte i = 0;
  for (; i < entryLen; i++) line[i] = '*';
  line[i] = '\0';
  show(label, line);
}

void resetEntry() {
  entryLen = 0;
  entry[0] = '\0';
}

void unlock() {
  digitalWrite(RELAY_PIN, HIGH);
  digitalWrite(LED_PIN, HIGH);
  show("OPEN", "Door unlocked");
  delay(OPEN_MS);
  digitalWrite(RELAY_PIN, LOW);
  digitalWrite(LED_PIN, LOW);
  wrong = 0;
  show("LOCKED", "Enter code, then #");
}

void handleLocked(char k) {
  if (k == '*') {
    mode = CHANGE_OLD;
    resetEntry();
    show("Change code", "Old code then #");
    return;
  }
  if (k == '#') {
    entry[entryLen] = '\0';
    if (entryLen == 4 && strcmp(entry, code) == 0) {
      unlock();
    } else {
      wrong++;
      beep(400);
      if (wrong >= MAX_WRONG) {
        lockedUntil = millis() + LOCKOUT_MS;
        show("LOCKOUT", "Wait 10 seconds");
        wrong = 0;
      } else {
        show("Wrong code", "Try again");
        delay(1000);
        show("LOCKED", "Enter code, then #");
      }
    }
    resetEntry();
    return;
  }
  if (k >= '0' && k <= '9' && entryLen < 4) {
    entry[entryLen++] = k;
    entry[entryLen] = '\0';
    showEntry("Code:");
  }
}

void handleChange(char k) {
  if (k == '*') {
    mode = LOCKED;
    resetEntry();
    show("LOCKED", "Enter code, then #");
    return;
  }
  if (k == '#') {
    entry[entryLen] = '\0';
    if (mode == CHANGE_OLD) {
      if (entryLen == 4 && strcmp(entry, code) == 0) {
        mode = CHANGE_NEW1;
        resetEntry();
        show("New code", "Type 4 digits, #");
      } else {
        beep(400);
        show("Old code wrong", "Back to locked");
        delay(1200);
        mode = LOCKED;
        resetEntry();
        show("LOCKED", "Enter code, then #");
      }
    } else if (mode == CHANGE_NEW1) {
      if (entryLen == 4) {
        strcpy(newCode, entry);
        mode = CHANGE_NEW2;
        resetEntry();
        show("Repeat new code", "Type it again, #");
      }
    } else if (mode == CHANGE_NEW2) {
      if (entryLen == 4 && strcmp(entry, newCode) == 0) {
        strcpy(code, newCode);
        show("Code saved", "Lock is ready");
        beep(120);
        delay(1200);
        mode = LOCKED;
        resetEntry();
        show("LOCKED", "Enter code, then #");
      } else {
        show("No match", "Start again");
        delay(1200);
        mode = CHANGE_NEW1;
        resetEntry();
        show("New code", "Type 4 digits, #");
      }
    }
    return;
  }
  if (k >= '0' && k <= '9' && entryLen < 4) {
    entry[entryLen++] = k;
    entry[entryLen] = '\0';
    showEntry(mode == CHANGE_OLD ? "Old code:" : "New code:");
  }
}

void setup() {
  pinMode(RELAY_PIN, OUTPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(LED_PIN, OUTPUT);
  digitalWrite(RELAY_PIN, LOW);
  digitalWrite(BUZZER_PIN, LOW);
  digitalWrite(LED_PIN, LOW);

  Wire.setSDA(4);
  Wire.setSCL(5);
  Wire.begin();
  if (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
    while (true) delay(1000);   // no OLED: check GP4, GP5 and 3V3
  }
  show("LOCKED", "Enter code, then #");
}

void loop() {
  if (lockedUntil != 0) {
    if (millis() < lockedUntil) return;
    lockedUntil = 0;
    show("LOCKED", "Enter code, then #");
  }
  char k = keypad.getKey();
  if (!k) return;
  if (mode == LOCKED) handleLocked(k);
  else handleChange(k);
}
