// Hallway lights that follow the walker. Two PIRs give the direction; a 74HC595 drives four LEDs.
// Wiring: PIR A VCC -> 5V, GND -> GND_2, SIG -> D2; PIR B VCC -> 5V, GND -> GND_2, SIG -> D3
//         LDR L1 -> 5V, L2 -> A0, 10 kOhm from L2 to GND_1 (lights need darkness)
//         74HC595 SER -> D11, SRCLK -> D12, RCLK -> D8, OE -> GND_1, SRCLR -> 5V, VCC -> 5V, GND -> GND_2
//         LEDs: QA..QD -> anode through 220 Ohm each; cathodes -> GND_1 (QA is the end-A LED)
//         manual button leg 1a -> D4, diagonal leg 2b -> GND_1
// Libraries: none

const int PIR_A = 2;
const int PIR_B = 3;
const int LIGHT_PIN = A0;
const int MANUAL_BUTTON = 4;
const int SER_PIN = 11;
const int SRCLK_PIN = 12;
const int RCLK_PIN = 8;
const int DARK_BELOW = 300;              // LDR divider reading below this counts as dark
const unsigned long STEP_MS = 400;       // time between LEDs in a sweep
const unsigned long HOLD_MS = 20000;     // lights stay on this long after the last movement
const unsigned long PAIR_MS = 3000;      // A and B within this time give a direction

enum State { OFF, SWEEP_FORWARD, SWEEP_BACK, HOLD, FADE_OUT, MANUAL };
State state = OFF;
unsigned long stateSince = 0;
unsigned long lastStepAt = 0;
unsigned long lastMotion = 0;
int step = 0;                            // how many LEDs the sweep has lit
byte leds = 0;                           // bit 0 = QA (end A), bit 3 = QD (end B)
unsigned long lastA = 0;                 // when each PIR last saw a rising edge
unsigned long lastB = 0;
bool prevA = false;
bool prevB = false;
bool manualOn = false;

void setState(State s) {
  state = s;
  stateSince = millis();
  lastStepAt = millis();
  step = 0;
}

void writeLeds(byte v) {
  digitalWrite(RCLK_PIN, LOW);
  shiftOut(SER_PIN, SRCLK_PIN, MSBFIRST, v);
  digitalWrite(RCLK_PIN, HIGH);
  leds = v;
}

bool pressed(int pin) {
  if (digitalRead(pin) == LOW) {
    delay(30);
    if (digitalRead(pin) == LOW) {
      while (digitalRead(pin) == LOW) {}
      return true;
    }
  }
  return false;
}

void setup() {
  Serial.begin(9600);
  pinMode(PIR_A, INPUT);
  pinMode(PIR_B, INPUT);
  pinMode(SER_PIN, OUTPUT);
  pinMode(SRCLK_PIN, OUTPUT);
  pinMode(RCLK_PIN, OUTPUT);
  pinMode(MANUAL_BUTTON, INPUT_PULLUP);
  writeLeds(0);
  setState(OFF);
}

void loop() {
  bool dark = analogRead(LIGHT_PIN) < DARK_BELOW;
  bool a = digitalRead(PIR_A) == HIGH;
  bool b = digitalRead(PIR_B) == HIGH;
  unsigned long now = millis();
  bool riseA = a && !prevA;
  bool riseB = b && !prevB;
  prevA = a;
  prevB = b;

  if (pressed(MANUAL_BUTTON)) {
    manualOn = !manualOn;
    if (manualOn) setState(MANUAL);
    else setState(FADE_OUT);
  }

  if (riseA) lastA = now;
  if (riseB) lastB = now;
  if (a || b) lastMotion = now;

  // A new walker: start a sweep if it is dark. The side that fired last sets the direction.
  // Direction: A then B within PAIR_MS is a walk from end A to end B (forward).
  // B then A is a walk back. A single trigger counts as entering at that end.
  if ((riseA || riseB) && (state == OFF) && dark) {
    bool aRecent = lastA && now - lastA < PAIR_MS;
    bool bRecent = lastB && now - lastB < PAIR_MS;
    bool forward = riseB ? aRecent : !bRecent;
    setState(forward ? SWEEP_FORWARD : SWEEP_BACK);
  }

  switch (state) {
    case OFF:
      writeLeds(0);
      break;
    case SWEEP_FORWARD:
    case SWEEP_BACK:
      if (now - lastStepAt >= STEP_MS) {
        lastStepAt = now;
        step++;
        byte v = 0;
        for (int i = 0; i < step; i++) {
          if (state == SWEEP_FORWARD) v |= (1 << i);
          else v |= (1 << (3 - i));
        }
        writeLeds(v);
        if (step >= 4) setState(HOLD);
      }
      break;
    case HOLD:
      writeLeds(0x0F);
      if (now - lastMotion > HOLD_MS) setState(FADE_OUT);
      break;
    case FADE_OUT:
      if (now - lastStepAt >= STEP_MS) {
        lastStepAt = now;
        if (leds == 0) {
          setState(OFF);
        } else {
          byte v = leds;
          for (int i = 3; i >= 0; i--) {  // switch off from the end B side first
            if (v & (1 << i)) {
              v &= ~(1 << i);
              break;
            }
          }
          writeLeds(v);
        }
      }
      break;
    case MANUAL:
      writeLeds(0x0F);
      break;
  }

  Serial.print("state ");
  Serial.print(state);
  Serial.print(" dark ");
  Serial.print(dark);
  Serial.print(" leds ");
  Serial.println(leds, BIN);
  delay(20);
}
