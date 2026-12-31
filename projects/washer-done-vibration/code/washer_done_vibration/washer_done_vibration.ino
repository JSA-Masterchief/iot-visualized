// Washing machine done detector.
// Wiring: vibration SW-420 VCC -> 5V, GND -> GND_1, SIG -> D2
//         LCD (I2C, 0x27) VCC -> 5V, GND -> GND_2, SDA -> SDA, SCL -> SCL
//         buzzer + -> D8, - -> GND_2
//         acknowledge button one leg -> D4, diagonal leg -> GND_3 (INPUT_PULLUP)
//         LED anode -> 220 Ohm -> D9, cathode -> GND_3

#include <Wire.h>
#include <LiquidCrystal_I2C.h>

const int VIB_PIN = 2;
const int BUZZER_PIN = 8;
const int LED_PIN = 9;
const int ACK_PIN = 4;

const unsigned long WINDOW_MS = 1000;       // length of one sampling window
const int MIN_EDGES = 3;                    // level changes in a window that count as shaking
const unsigned long QUIET_MS = 180000UL;    // 3 minutes still = done (use 15000 to test)
const unsigned long BEEP_EVERY_MS = 2000;

enum WashState { WASH_IDLE, WASH_RUNNING, WASH_DONE };
WashState washState = WASH_IDLE;

LiquidCrystal_I2C lcd(0x27, 16, 2);

int lastLevel = LOW;
int edges = 0;
unsigned long windowStart = 0;
unsigned long lastActivity = 0;
unsigned long runStart = 0;
unsigned long lastBeep = 0;
bool lampOn = false;

void printClock(unsigned long ms) {
  unsigned long secs = ms / 1000;
  unsigned long mins = secs / 60;
  if (mins < 10) lcd.print("0");
  lcd.print(mins);
  lcd.print(":");
  if (secs % 60 < 10) lcd.print("0");
  lcd.print(secs % 60);
}

void showScreen(unsigned long now) {
  lcd.setCursor(0, 0);
  if (washState == WASH_IDLE) {
    lcd.print("Washer idle     ");
    lcd.setCursor(0, 1);
    lcd.print("waiting for spin");
  } else if (washState == WASH_RUNNING) {
    lcd.print("Washer running  ");
    lcd.setCursor(0, 1);
    lcd.print("elapsed ");
    printClock(now - runStart);
    lcd.print("   ");
  } else {
    lcd.print("Washer DONE!    ");
    lcd.setCursor(0, 1);
    lcd.print("press to reset  ");
  }
}

// True once per press, after a 40 ms debounce.
bool ackPressed() {
  static bool lastAck = HIGH;
  static unsigned long lastChange = 0;
  bool level = digitalRead(ACK_PIN);
  if (level != lastAck && millis() - lastChange > 40) {
    lastChange = millis();
    lastAck = level;
    if (level == LOW) {
      return true;
    }
  }
  return false;
}

void setup() {
  pinMode(VIB_PIN, INPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(LED_PIN, OUTPUT);
  pinMode(ACK_PIN, INPUT_PULLUP);
  lcd.init();
  lcd.backlight();
  lastLevel = digitalRead(VIB_PIN);
  windowStart = millis();
  showScreen(millis());
}

void loop() {
  unsigned long now = millis();

  // Count level changes on the sensor: a shaking machine changes them many times a second.
  int level = digitalRead(VIB_PIN);
  if (level != lastLevel) {
    edges++;
    lastLevel = level;
  }

  // Once per window, decide whether the machine is shaking, then update the state.
  if (now - windowStart >= WINDOW_MS) {
    windowStart = now;
    bool shaking = edges >= MIN_EDGES;
    edges = 0;

    if (shaking) {
      lastActivity = now;
      if (washState == WASH_IDLE) {
        washState = WASH_RUNNING;
        runStart = now;
      }
    }
    if (washState == WASH_RUNNING && now - lastActivity >= QUIET_MS) {
      washState = WASH_DONE;
      lastBeep = 0;
    }
    showScreen(now);
  }

  // The done alarm: beep and blink the LED every two seconds until acknowledged.
  if (washState == WASH_DONE) {
    if (now - lastBeep >= BEEP_EVERY_MS) {
      lastBeep = now;
      tone(BUZZER_PIN, 2000, 400);
      lampOn = !lampOn;
      digitalWrite(LED_PIN, lampOn ? HIGH : LOW);
    }
  }

  if (ackPressed() && washState == WASH_DONE) {
    noTone(BUZZER_PIN);
    digitalWrite(LED_PIN, LOW);
    lampOn = false;
    washState = WASH_IDLE;
    showScreen(now);
  }
}
