// Shed alarm on a Pico 2. Keypad rows GP6-GP9, columns GP10-GP13.
// Door reed on GP14 (INPUT_PULLUP, reads LOW when closed), PIR on GP15,
// siren buzzer on GP16, armed LED on GP17, OLED on I2C0 (GP4, GP5).
// States: DISARMED -> EXIT (20 s) -> ARMED -> ENTRY (15 s) -> ALARM.
#include <string.h>
#include <Wire.h>
#include <Keypad.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const byte ROWS = 4, COLS = 4;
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

const int DOOR_PIN = 14;
const int PIR_PIN = 15;
const int SIREN_PIN = 16;
const int ARMED_LED = 17;
const unsigned long EXIT_MS = 20000;
const unsigned long ENTRY_MS = 15000;
const char CODE[] = "1234";

enum State { DISARMED, EXIT_DELAY, ARMED, ENTRY_DELAY, ALARM };
State state = DISARMED;
unsigned long stateSince = 0;
char entry[5];
byte entryLen = 0;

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

void setState(State s) {
  state = s;
  stateSince = millis();
  entryLen = 0;
  entry[0] = '\0';
}

bool doorOpen() { return digitalRead(DOOR_PIN) == HIGH; }

void checkCode(char k) {
  if (k == '#') {
    entry[entryLen] = '\0';
    bool ok = (entryLen == 4 && strcmp(entry, CODE) == 0);
    if (ok) {
      setState(DISARMED);
      show("DISARMED", "Code accepted");
      delay(1200);
    } else {
      show("Wrong code", "Try again");
      delay(1000);
    }
    entryLen = 0;
    entry[0] = '\0';
    return;
  }
  if (k >= '0' && k <= '9' && entryLen < 4) {
    entry[entryLen++] = k;
    entry[entryLen] = '\0';
  }
}

void setup() {
  pinMode(DOOR_PIN, INPUT_PULLUP);
  pinMode(PIR_PIN, INPUT);
  pinMode(SIREN_PIN, OUTPUT);
  pinMode(ARMED_LED, OUTPUT);
  digitalWrite(SIREN_PIN, LOW);
  digitalWrite(ARMED_LED, LOW);

  Wire.setSDA(4);
  Wire.setSCL(5);
  Wire.begin();
  if (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
    while (true) delay(1000);
  }
  setState(DISARMED);
  show("DISARMED", "Press A to arm");
}

void loop() {
  char k = keypad.getKey();
  unsigned long elapsed = millis() - stateSince;

  switch (state) {
    case DISARMED:
      if (k == 'A') {
        setState(EXIT_DELAY);
        show("Leave now", "20 seconds");
      } else if (k) {
        show("DISARMED", "Press A to arm");
      }
      break;

    case EXIT_DELAY: {
      unsigned long left = (EXIT_MS > elapsed) ? (EXIT_MS - elapsed) / 1000 : 0;
      char line[16];
      snprintf(line, sizeof(line), "Exit: %lu s", left);
      show("Leave now", line);
      if (elapsed >= EXIT_MS) {
        setState(ARMED);
        digitalWrite(ARMED_LED, HIGH);
        show("ARMED", "Door and PIR live");
      }
      break;
    }

    case ARMED:
      if (doorOpen() || digitalRead(PIR_PIN) == HIGH) {
        setState(ENTRY_DELAY);
        show("Entry!", "Type code, #");
      }
      break;

    case ENTRY_DELAY: {
      unsigned long left = (ENTRY_MS > elapsed) ? (ENTRY_MS - elapsed) / 1000 : 0;
      char line[16];
      snprintf(line, sizeof(line), "Code in %lu s", left);
      show("Entry!", line);
      checkCode(k);
      if (state == ENTRY_DELAY && elapsed >= ENTRY_MS) {
        setState(ALARM);
      }
      break;
    }

    case ALARM:
      digitalWrite(SIREN_PIN, (millis() / 250) % 2 ? HIGH : LOW);
      show("ALARM", "Type code, #");
      checkCode(k);
      if (state == DISARMED) digitalWrite(SIREN_PIN, LOW);
      break;
  }

  if (state == DISARMED) {
    digitalWrite(ARMED_LED, LOW);
    digitalWrite(SIREN_PIN, LOW);
  }
  delay(20);
}
