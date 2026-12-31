// Two-player chess clock with an LCD, two turn LEDs and a buzzer.
// Wiring: player A button -> D2, player B button -> D3, reset button -> D4
//         each button's other leg to GND_1 (INPUT_PULLUP, press reads LOW)
//         LED A anode through 220 Ohm -> D8, LED B anode through 220 Ohm -> D9, cathodes -> GND_2
//         passive buzzer + -> D10, - -> GND_2
//         LCD (I2C, 0x27) VCC -> 5V, GND -> GND_2, SDA -> SDA, SCL -> SCL

#include <Wire.h>
#include <LiquidCrystal_I2C.h>

const long TIME_EACH_MS = 300000L;      // five minutes each
const int BUTTON_PIN[3] = {2, 3, 4};    // [0] player A, [1] player B, [2] reset
const int LED_A = 8;
const int LED_B = 9;
const int BUZZER_PIN = 10;
const unsigned long DEBOUNCE_MS = 30;
const unsigned long SHOW_EVERY_MS = 250;
const unsigned long ALARM_EVERY_MS = 1000;

LiquidCrystal_I2C lcd(0x27, 16, 2);

long remainingA = TIME_EACH_MS;
long remainingB = TIME_EACH_MS;
int running = 0;         // 0 = not started, 1 = A's clock runs, 2 = B's clock runs
int flagged = 0;         // 0 = nobody, 1 = A ran out of time, 2 = B ran out
unsigned long segStart = 0;
unsigned long lastShow = 0;
unsigned long lastAlarm = 0;

bool lastRaw[3];
bool stableState[3];
unsigned long changedAt[3];

// True on the press edge of button i, after a debounce.
bool pressedEdge(int i) {
  bool raw = (digitalRead(BUTTON_PIN[i]) == LOW);
  unsigned long now = millis();
  if (raw != lastRaw[i]) {
    lastRaw[i] = raw;
    changedAt[i] = now;
  }
  if (now - changedAt[i] >= DEBOUNCE_MS && raw != stableState[i]) {
    stableState[i] = raw;
    return raw;
  }
  return false;
}

// Time left for a player, counting the running clock down to now.
long remainingOf(int who, unsigned long now) {
  long left = (who == 1) ? remainingA : remainingB;
  if (running == who) {
    left -= (long)(now - segStart);
  }
  return left;
}

// Store the time used by the running clock, up to now.
void settle(unsigned long now) {
  long used = (long)(now - segStart);
  if (running == 1) {
    remainingA -= used;
  } else if (running == 2) {
    remainingB -= used;
  }
  segStart = now;
}

void resetClocks() {
  remainingA = TIME_EACH_MS;
  remainingB = TIME_EACH_MS;
  running = 0;
  flagged = 0;
  noTone(BUZZER_PIN);
  digitalWrite(LED_A, LOW);
  digitalWrite(LED_B, LOW);
  lcd.clear();
}

// A press by player 'who' (1 or 2). The first press of A starts the game;
// after that, a player's press ends their turn and starts the other clock.
void pressPlayer(int who, unsigned long now) {
  if (flagged) {
    return;
  }
  if (running == 0) {
    if (who == 1) {
      running = 1;
      segStart = now;
    }
    return;
  }
  if (running == who) {
    settle(now);
    running = 3 - who;   // 1 becomes 2, 2 becomes 1
    segStart = now;
  }
}

void printClock(long ms) {
  if (ms < 0) {
    ms = 0;
  }
  long secs = (ms + 999) / 1000;   // round up, so 00:00 only when time is really up
  long mins = secs / 60;
  if (mins < 10) {
    lcd.print("0");
  }
  lcd.print(mins);
  lcd.print(":");
  if (secs % 60 < 10) {
    lcd.print("0");
  }
  lcd.print(secs % 60);
}

void showClocks(unsigned long now) {
  lcd.setCursor(0, 0);
  lcd.print("A ");
  printClock(remainingOf(1, now));
  lcd.print(running == 1 ? " <<        " : "          ");

  lcd.setCursor(0, 1);
  if (flagged) {
    lcd.print(flagged == 1 ? "A ran out!     " : "B ran out!     ");
    return;
  }
  lcd.print("B ");
  printClock(remainingOf(2, now));
  lcd.print(running == 2 ? " <<        " : "          ");
}

void setup() {
  for (int i = 0; i < 3; i++) {
    pinMode(BUTTON_PIN[i], INPUT_PULLUP);
  }
  pinMode(LED_A, OUTPUT);
  pinMode(LED_B, OUTPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  lcd.init();
  lcd.backlight();
  resetClocks();
  showClocks(millis());
}

void loop() {
  unsigned long now = millis();

  if (pressedEdge(2)) {
    resetClocks();
    showClocks(now);
    return;
  }
  if (pressedEdge(0)) {
    pressPlayer(1, now);
  }
  if (pressedEdge(1)) {
    pressPlayer(2, now);
  }

  // Running out of time flags that player and stops both clocks.
  if (running != 0 && remainingOf(running, now) <= 0) {
    settle(now);
    flagged = running;
    running = 0;
  }

  if (flagged && now - lastAlarm >= ALARM_EVERY_MS) {
    lastAlarm = now;
    tone(BUZZER_PIN, 2200, 300);
  }

  digitalWrite(LED_A, running == 1 ? HIGH : LOW);
  digitalWrite(LED_B, running == 2 ? HIGH : LOW);

  if (now - lastShow >= SHOW_EVERY_MS) {
    lastShow = now;
    showClocks(now);
  }
}
