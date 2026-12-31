// Spin a stepper with the STSPIN220: STEP and DIR only, library-free.
// Wiring: VDD -> 5V, GND -> GND, STEP -> D2, DIR -> D3, EN -> D4. Motor power goes to the terminal block, not the Arduino.
// Set the current potentiometer before connecting a motor (guide).

const int PIN_STEP = 2;
const int PIN_DIR = 3;
const int PIN_EN = 4;

void setup() {
  pinMode(PIN_STEP, OUTPUT);
  pinMode(PIN_DIR, OUTPUT);
  pinMode(PIN_EN, OUTPUT);
  digitalWrite(PIN_EN, HIGH);     // high enables the outputs
}

void loop() {
  digitalWrite(PIN_DIR, HIGH);
  for (int i = 0; i < 800; i++) {    // 800 microsteps one way
    digitalWrite(PIN_STEP, HIGH);
    delayMicroseconds(800);
    digitalWrite(PIN_STEP, LOW);
    delayMicroseconds(800);
  }
  delay(500);
  digitalWrite(PIN_DIR, LOW);
  for (int i = 0; i < 800; i++) {    // and back
    digitalWrite(PIN_STEP, HIGH);
    delayMicroseconds(800);
    digitalWrite(PIN_STEP, LOW);
    delayMicroseconds(800);
  }
  delay(500);
}
