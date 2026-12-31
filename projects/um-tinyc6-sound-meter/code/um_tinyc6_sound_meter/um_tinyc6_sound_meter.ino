// Three-LED sound meter on a UM TinyC6: sound sensor analog output on IO2, LEDs on IO1, IO3 and IO11 (through 220 Ohm).
const int SOUND_PIN = 2;
const int LEDS[3] = {1, 3, 11};
const int LEVEL_STEP = 60;      // ADC counts of swing above the quiet level for each LED step

int quiet = 0;

int swing() {                   // peak-to-peak output over 30 ms
  int lo = 4095, hi = 0;
  unsigned long start = millis();
  while (millis() - start < 30) {
    int v = analogRead(SOUND_PIN);
    if (v < lo) lo = v;
    if (v > hi) hi = v;
  }
  return hi - lo;
}

void setup() {
  Serial.begin(115200);
  analogReadResolution(12);
  for (int i = 0; i < 3; i++) pinMode(LEDS[i], OUTPUT);
  long sum = 0;
  for (int i = 0; i < 40; i++) sum += swing();
  quiet = sum / 40;
  Serial.print("quiet level "); Serial.println(quiet);
}

void loop() {
  int level = swing() - quiet;
  int steps = level / LEVEL_STEP;
  for (int i = 0; i < 3; i++) {
    digitalWrite(LEDS[i], steps > i ? HIGH : LOW);
  }
  Serial.print("level "); Serial.println(level);
  delay(40);
}
