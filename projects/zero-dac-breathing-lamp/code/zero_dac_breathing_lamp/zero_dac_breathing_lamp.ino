// Breathing lamp on the Arduino Zero DAC.
// A0 is a real digital-to-analog output, so the LED fades in
// smooth steps read from a sine table.

const int LAMP_PIN = A0;
const int STEPS = 64;
const unsigned long PERIOD_MS = 3000;  // one full breath

int wave[STEPS];

void setup() {
  Serial.begin(115200);
  analogWriteResolution(10);           // the DAC takes 0..1023

  for (int i = 0; i < STEPS; i++) {
    float angle = 2.0 * PI * i / STEPS;
    wave[i] = (int)(511.5 + 511.5 * sin(angle));
  }
}

void loop() {
  unsigned long stepMs = PERIOD_MS / STEPS;

  for (int i = 0; i < STEPS; i++) {
    analogWrite(LAMP_PIN, wave[i]);
    Serial.print("step ");
    Serial.print(i);
    Serial.print(" level ");
    Serial.println(wave[i]);
    delay(stepMs);
  }
}
