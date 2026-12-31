// Home alarm on a LOLIN D32.
// Keypad rows GPIO13, 14, 27, 26; columns GPIO25, 33, 32, 4.
// Motion sensor OUT on GPIO36 (VP), door reed on GPIO23 (closed = LOW),
// siren on GPIO19, armed LED on GPIO18, OLED on SDA GPIO21 / SCL GPIO22.
// Key D arms the system. Type the code and # to disarm.

#include <Wire.h>
#include <Keypad.h>
#include <Adafruit_SSD1306.h>

const char CODE[] = "1234";
const unsigned long EXIT_MS = 10000;     // time to leave after pressing D
const unsigned long ENTRY_MS = 15000;    // time to type the code after a trigger
const int MOTION_PIN = 36;
const int DOOR_PIN = 23;
const int SIREN_PIN = 19;
const int LED_PIN = 18;

const byte ROWS = 4, COLS = 4;
char keys[ROWS][COLS] = {
  {'1', '2', '3', 'A'},
  {'4', '5', '6', 'B'},
  {'7', '8', '9', 'C'},
  {'*', '0', '#', 'D'}
};
byte rowPins[ROWS] = {13, 14, 27, 26};
byte colPins[COLS] = {25, 33, 32, 4};
Keypad keypad = Keypad(makeKeymap(keys), rowPins, colPins, ROWS, COLS);
Adafruit_SSD1306 display(128, 32, &Wire, -1);

enum State { DISARMED, EXIT_DELAY, ARMED, ENTRY_DELAY, ALARM };
State state = DISARMED;
unsigned long stateStart = 0;
String typed = "";

void sirenTone(bool on) {
  if (on) ledcWriteTone(SIREN_PIN, 1800);
  else ledcWriteTone(SIREN_PIN, 0);
}

bool doorOpen() { return digitalRead(DOOR_PIN) == HIGH; }
bool motionSeen() { return digitalRead(MOTION_PIN) == HIGH; }

const char *stateName() {
  switch (state) {
    case DISARMED: return "DISARMED";
    case EXIT_DELAY: return "LEAVE NOW";
    case ARMED: return "ARMED";
    case ENTRY_DELAY: return "ENTRY!";
    case ALARM: return "ALARM!";
  }
  return "";
}

void show() {
  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(2);
  display.setCursor(0, 0);
  display.print(stateName());
  display.setTextSize(1);
  display.setCursor(0, 22);
  if (state == ENTRY_DELAY || state == EXIT_DELAY) {
    unsigned long limit = (state == ENTRY_DELAY) ? ENTRY_MS : EXIT_MS;
    long left = (long)(limit - (millis() - stateStart)) / 1000;
    display.print("Seconds left: ");
    display.print(left < 0 ? 0 : left);
  } else {
    display.print("Code: ");
    display.print(typed);
  }
  display.display();
}

void setState(State s) {
  state = s;
  stateStart = millis();
  digitalWrite(LED_PIN, s == ARMED || s == ENTRY_DELAY || s == ALARM);
  sirenTone(s == ALARM);
}

void tryCode() {
  if (typed == CODE) {
    setState(DISARMED);
    Serial.println("Disarmed");
  } else {
    Serial.println("Wrong code");
    ledcWriteTone(SIREN_PIN, 400);
    delay(200);
    sirenTone(state == ALARM);
  }
  typed = "";
}

void handleKey(char k) {
  if (k == 'D' && state == DISARMED) {
    typed = "";
    setState(EXIT_DELAY);
    Serial.println("Arming in 10 s");
    return;
  }
  if (state == DISARMED) return;
  if (k == '#') {
    tryCode();
  } else if (k == '*') {
    typed = "";
  } else if (k >= '0' && k <= '9' && typed.length() < 8) {
    typed += k;
  }
}

void setup() {
  Serial.begin(115200);
  pinMode(MOTION_PIN, INPUT);
  pinMode(DOOR_PIN, INPUT_PULLUP);
  pinMode(LED_PIN, OUTPUT);
  ledcAttach(SIREN_PIN, 2000, 8);
  ledcWriteTone(SIREN_PIN, 0);
  Wire.begin(21, 22);
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  keypad.setDebounceTime(40);
  setState(DISARMED);
}

void loop() {
  char k = keypad.getKey();
  if (k) handleKey(k);

  unsigned long elapsed = millis() - stateStart;
  bool intruder = motionSeen() || doorOpen();

  switch (state) {
    case EXIT_DELAY:
      if (elapsed >= EXIT_MS) setState(ARMED);
      break;
    case ARMED:
      if (intruder) setState(ENTRY_DELAY);
      break;
    case ENTRY_DELAY:
      if (elapsed >= ENTRY_MS) setState(ALARM);
      break;
    default:
      break;
  }

  show();
  delay(100);
}
