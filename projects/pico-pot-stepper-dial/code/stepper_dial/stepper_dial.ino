// Stepper dial on the Pico. A4988: STEP GP10, DIR GP11 (EN, RST and SLP tied).
// Knob wiper on ADC0 (GP26) sets the target position within one turn.
const int STEP_PIN = 10;
const int DIR_PIN = 11;
const int KNOB_PIN = 26;
const long STEPS_PER_TURN = 200;        // full steps for a 1.8 degree motor
const unsigned long STEP_US = 1500;     // time per step: larger is slower

long position = 0;
long target = 0;

void stepOnce(bool forward) {
  digitalWrite(DIR_PIN, forward ? HIGH : LOW);
  digitalWrite(STEP_PIN, HIGH);
  delayMicroseconds(3);
  digitalWrite(STEP_PIN, LOW);
  position += forward ? 1 : -1;
  delayMicroseconds(STEP_US);
}

void setup() {
  pinMode(STEP_PIN, OUTPUT);
  pinMode(DIR_PIN, OUTPUT);
  digitalWrite(STEP_PIN, LOW);
  analogReadResolution(12);
  Serial.begin(115200);
}

void loop() {
  int raw = analogRead(KNOB_PIN);                         // 0 to 4095
  target = (long)raw * STEPS_PER_TURN / 4095;

  // Take a few steps per loop so the knob stays responsive.
  for (int i = 0; i < 20 && position != target; i++) {
    stepOnce(target > position);
  }

  Serial.print("knob ");
  Serial.print(raw);
  Serial.print("  target ");
  Serial.print(target);
  Serial.print("  position ");
  Serial.println(position);
  delay(20);
}
