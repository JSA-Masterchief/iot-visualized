// Tank filler on a Pico 2. Two float reeds with internal pull-ups: LOW_PIN GP14
// (closed when the water is at the low mark) and HIGH_PIN GP15 (closed at full).
// TB6612 channel 1: DIR1 GP10, PWM1 GP11, pump on M1. Alarm buzzer GP16, full LED GP17.
// States: IDLE (full or enough water), FILLING, FAULT (pump ran with no rise).
const int LOW_PIN = 14;
const int HIGH_PIN = 15;
const int DIR1 = 10;
const int PWM1 = 11;
const int BUZZER_PIN = 16;
const int FULL_LED = 17;
const int PUMP_SPEED = 200;          // 0 to 255
const unsigned long DRY_RUN_MS = 90000UL;   // no rise for this long = fault

enum State { IDLE, FILLING, FAULT };
State state = IDLE;
unsigned long fillStart = 0;
bool lastLow = true;
bool lastHigh = true;

bool lowReached() { return digitalRead(LOW_PIN) == LOW; }    // closed = water above low mark
bool fullReached() { return digitalRead(HIGH_PIN) == LOW; }  // closed = full

void pumpOn() {
  digitalWrite(DIR1, HIGH);
  analogWrite(PWM1, PUMP_SPEED);
}

void pumpOff() {
  analogWrite(PWM1, 0);
}

void beepFault(bool on) {
  digitalWrite(BUZZER_PIN, on ? HIGH : LOW);
}

void setup() {
  pinMode(LOW_PIN, INPUT_PULLUP);
  pinMode(HIGH_PIN, INPUT_PULLUP);
  pinMode(DIR1, OUTPUT);
  pinMode(PWM1, OUTPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(FULL_LED, OUTPUT);
  pumpOff();
  beepFault(false);
  digitalWrite(FULL_LED, LOW);
  Serial.begin(115200);
}

void loop() {
  bool full = fullReached();
  bool low = lowReached();

  if (full) {
    if (state != IDLE) Serial.println("Full: pump off");
    pumpOff();
    state = IDLE;
    beepFault(false);
    digitalWrite(FULL_LED, HIGH);
  } else {
    digitalWrite(FULL_LED, LOW);
    if (state == IDLE && !low) {
      state = FILLING;
      fillStart = millis();
      Serial.println("Below low mark: filling");
    }
    if (state == FILLING) {
      pumpOn();
      if (millis() - fillStart > DRY_RUN_MS) {
        pumpOff();
        state = FAULT;
        Serial.println("FAULT: level did not rise. Check the pump and the tank.");
      }
    }
    if (state == FAULT) {
      beepFault((millis() / 300) % 2 == 0);
    }
  }

  if (low != lastLow || full != lastHigh) {
    Serial.print("low ");
    Serial.print(low ? "wet" : "dry");
    Serial.print("  full ");
    Serial.println(full ? "yes" : "no");
    lastLow = low;
    lastHigh = full;
  }
  delay(50);
}
