// Silent stepper with an encoder knob (TMC2209 breakout).
// Wiring: STEP D2, DIR D3, EN tied to GND, encoder CLK D5, DT D6, SW D7, buzzer D8.

const int PIN_STEP = 2;
const int PIN_DIR = 3;
const int PIN_CLK = 5;
const int PIN_DT = 6;
const int PIN_SW = 7;
const int PIN_BUZZ = 8;

// Half-period of one microstep in microseconds. Smaller is faster.
int halfPeriodUs = 800;
const int FASTEST_US = 200;
const int SLOWEST_US = 2500;

bool direction = true;          // true = clockwise
bool stepLevel = false;
int lastClk = HIGH;
bool lastSw = HIGH;
unsigned long lastSwitchMs = 0;

void beep(int ms) {
  digitalWrite(PIN_BUZZ, HIGH);
  delay(ms);
  digitalWrite(PIN_BUZZ, LOW);
}

void setup() {
  pinMode(PIN_STEP, OUTPUT);
  pinMode(PIN_DIR, OUTPUT);
  pinMode(PIN_BUZZ, OUTPUT);
  pinMode(PIN_CLK, INPUT_PULLUP);
  pinMode(PIN_DT, INPUT_PULLUP);
  pinMode(PIN_SW, INPUT_PULLUP);
  digitalWrite(PIN_DIR, direction ? HIGH : LOW);
  digitalWrite(PIN_STEP, LOW);
  digitalWrite(PIN_BUZZ, LOW);
  Serial.begin(9600);
  Serial.println("TMC2209 encoder speed ready");
}

void readEncoder() {
  int clk = digitalRead(PIN_CLK);
  if (clk != lastClk && clk == LOW) {           // one detent on the falling edge of CLK
    if (digitalRead(PIN_DT) == HIGH) {
      halfPeriodUs -= 50;                       // clockwise: faster (shorter wait)
    } else {
      halfPeriodUs += 50;                       // anticlockwise: slower
    }
    halfPeriodUs = constrain(halfPeriodUs, FASTEST_US, SLOWEST_US);
    Serial.print("half-period us: ");
    Serial.println(halfPeriodUs);
  }
  lastClk = clk;
}

void readButton() {
  int sw = digitalRead(PIN_SW);
  if (lastSw == HIGH && sw == LOW && millis() - lastSwitchMs > 250) {
    direction = !direction;
    digitalWrite(PIN_DIR, direction ? HIGH : LOW);
    lastSwitchMs = millis();
    Serial.println(direction ? "clockwise" : "anticlockwise");
    beep(80);
  }
  lastSw = sw;
}

void loop() {
  readEncoder();
  readButton();

  stepLevel = !stepLevel;
  digitalWrite(PIN_STEP, stepLevel ? HIGH : LOW);
  delayMicroseconds(halfPeriodUs);
}
