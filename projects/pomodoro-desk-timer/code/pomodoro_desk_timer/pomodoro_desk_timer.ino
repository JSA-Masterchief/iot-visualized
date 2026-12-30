// Pomodoro desk timer: encoder sets work minutes; 5-minute breaks; pauses after a minute with no movement; long press resets.
// Wiring: LCD RS D12, E D11, D4 D5, D5 D4, D6 D3, D7 D2, RW GND_2, VSS GND_1, VDD 5V, A 220 Ohm to 5V, K GND_3; contrast pot
//         encoder A -> D6, B -> D7, C -> GND_1, SW1 -> D8, SW2 -> GND_2
//         buzzer VCC -> 5V, GND -> GND_2, SIG -> D9
//         work LED anode -> D10 through 220 Ohm; break LED anode -> A0 through 220 Ohm; cathodes -> GND_2
//         PIR VCC -> 5V, GND -> GND_2, SIG -> A1
// Libraries: "LiquidCrystal"

#include <LiquidCrystal.h>

LiquidCrystal lcd(12, 11, 5, 4, 3, 2);   // RS, E, D4, D5, D6, D7
const int ENC_A = 6;
const int ENC_B = 7;
const int ENC_BUTTON = 8;
const int BUZZ_PIN = 9;
const int WORK_LED = 10;
const int BREAK_LED = A0;
const int PIR_PIN = A1;
const unsigned long BREAK_MS = 5UL * 60000UL;
const unsigned long AWAY_MS = 60000UL;  // no movement this long pauses the timer
const unsigned long LONG_PRESS_MS = 2000;

enum State { SETUP, WORK, BREAK, PAUSED, AWAY };
State state = SETUP;
State resumeTo = WORK;                   // WORK or BREAK: the phase to return to
int workMinutes = 25;
unsigned long remainingMs = 0;
unsigned long lastTick = 0;
unsigned long lastMotion = 0;
int lastA = HIGH;
int cycles = 0;

int readEncoder() {
  int a = digitalRead(ENC_A);
  int d = 0;
  if (lastA == HIGH && a == LOW) {
    d = digitalRead(ENC_B) == HIGH ? +1 : -1;
  }
  lastA = a;
  return d;
}

// 0 = no press, 1 = short press, 2 = long press
int readPress() {
  if (digitalRead(ENC_BUTTON) == LOW) {
    delay(30);
    if (digitalRead(ENC_BUTTON) == LOW) {
      unsigned long t = millis();
      while (digitalRead(ENC_BUTTON) == LOW) {}
      return (millis() - t >= LONG_PRESS_MS) ? 2 : 1;
    }
  }
  return 0;
}

void beep(int times) {
  for (int i = 0; i < times; i++) {
    digitalWrite(BUZZ_PIN, HIGH);
    delay(150);
    digitalWrite(BUZZ_PIN, LOW);
    delay(150);
  }
}

void printMinSec(unsigned long ms) {
  unsigned long s = (ms + 999) / 1000;
  if (s / 60 < 10) lcd.print('0');
  lcd.print(s / 60);
  lcd.print(':');
  if (s % 60 < 10) lcd.print('0');
  lcd.print(s % 60);
}

void startWork() {
  remainingMs = workMinutes * 60000UL;
  state = WORK;
}

void setup() {
  Serial.begin(9600);
  pinMode(ENC_A, INPUT_PULLUP);
  pinMode(ENC_B, INPUT_PULLUP);
  pinMode(ENC_BUTTON, INPUT_PULLUP);
  pinMode(BUZZ_PIN, OUTPUT);
  pinMode(WORK_LED, OUTPUT);
  pinMode(BREAK_LED, OUTPUT);
  pinMode(PIR_PIN, INPUT);
  lcd.begin(16, 2);
  lastA = digitalRead(ENC_A);
  lastTick = millis();
  lastMotion = millis();
}

void loop() {
  unsigned long now = millis();
  bool motion = digitalRead(PIR_PIN) == HIGH;
  if (motion) lastMotion = now;

  // Encoder: changes the work time on the setup screen.
  int d = readEncoder();
  if (d != 0 && state == SETUP) {
    workMinutes = constrain(workMinutes + d, 1, 60);
  }

  int p = readPress();
  if (p == 2) {                          // long press: back to setup from anywhere
    state = SETUP;
    digitalWrite(WORK_LED, LOW);
    digitalWrite(BREAK_LED, LOW);
  } else if (p == 1) {
    if (state == SETUP) {
      startWork();
      lastTick = now;
    } else if (state == WORK || state == BREAK) {
      resumeTo = state;
      state = PAUSED;
    } else if (state == PAUSED || state == AWAY) {
      state = resumeTo;
      lastTick = now;
    }
  }

  // Count down while running; pause if nobody has moved for a minute during work.
  bool running = state == WORK || state == BREAK;
  if (state == WORK && now - lastMotion > AWAY_MS) {
    resumeTo = WORK;
    state = AWAY;                        // nobody at the desk: pause
  } else if (state == AWAY && motion) {
    state = resumeTo;                    // someone is back: carry on
    lastTick = now;
  }
  if (state == WORK || state == BREAK) {
    unsigned long dt = now - lastTick;
    if (remainingMs > dt) remainingMs -= dt;
    else remainingMs = 0;
  }
  lastTick = now;

  if ((state == WORK || state == BREAK) && remainingMs == 0) {
    beep(3);
    if (state == WORK) {
      cycles++;
      state = BREAK;
      remainingMs = BREAK_MS;
    } else {
      state = WORK;
      remainingMs = workMinutes * 60000UL;
    }
  }

  // Outputs and screen.
  bool blink = (now / 400) % 2;
  digitalWrite(WORK_LED, state == WORK ? HIGH : ((state == PAUSED || state == AWAY) && blink ? HIGH : LOW));
  digitalWrite(BREAK_LED, state == BREAK ? HIGH : ((state == PAUSED || state == AWAY) && !blink ? HIGH : LOW));

  lcd.clear();
  lcd.setCursor(0, 0);
  if (state == SETUP) {
    lcd.print("work ");
    lcd.print(workMinutes);
    lcd.print(" min");
    lcd.setCursor(0, 1);
    lcd.print("press to start");
  } else {
    lcd.print(state == BREAK ? "BREAK " : "WORK  ");
    printMinSec(remainingMs);
    lcd.print("  #");
    lcd.print(cycles);
    lcd.setCursor(0, 1);
    if (state == PAUSED) lcd.print("paused");
    else if (state == AWAY) lcd.print("away - paused");
    else lcd.print(motion ? "at desk" : "press = pause");
  }

  Serial.print("state ");
  Serial.print(state);
  Serial.print(" remaining ");
  Serial.println(remainingMs);
  delay(100);
}
