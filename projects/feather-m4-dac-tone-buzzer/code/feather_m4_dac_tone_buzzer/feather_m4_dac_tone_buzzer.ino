// DAC sine tones on the Adafruit Feather M4 Express.
// A0 is a real DAC. A 64-step sine table is written out at a rate set by
// the pot on A1, which gives a tone from about 200 Hz to 1 kHz.
const int DAC_PIN = A0;
const int POT_PIN = A1;
const int STEPS = 64;

int wave[STEPS];

void setup() {
  Serial.begin(115200);
  analogWriteResolution(10);      // the DAC takes 0..1023
  analogReadResolution(12);

  for (int i = 0; i < STEPS; i++) {
    wave[i] = (int)(511.5 + 511.5 * sin(2.0 * PI * i / STEPS));
  }
}

void loop() {
  int raw = analogRead(POT_PIN);                       // 0..4095
  float freq = 200.0 + (raw / 4095.0) * 800.0;         // 200 Hz .. 1000 Hz
  unsigned long stepMicros = (unsigned long)(1000000.0 / (freq * STEPS));

  for (int i = 0; i < STEPS; i++) {
    analogWrite(DAC_PIN, wave[i]);
    delayMicroseconds(stepMicros);
  }

  static unsigned long lastPrint = 0;
  if (millis() - lastPrint >= 500) {
    lastPrint = millis();
    Serial.print("freq Hz ");
    Serial.println(freq, 0);
  }
}
