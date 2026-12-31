// Sound-level lamp on a LOLIN D32.
// Sound sensor analog output on GPIO34. LEDs on GPIO25 (low) and GPIO26 (high).
// Each reading is the peak-to-peak swing over a 50 ms window.

const int MIC_PIN = 34;
const int LOW_LED = 25;
const int HIGH_LED = 26;
const int LOW_LEVEL = 250;    // peak-to-peak millivolts for the first LED
const int HIGH_LEVEL = 700;   // peak-to-peak millivolts for the second LED

int peakToPeakMv() {
  int lo = 4095, hi = 0;
  unsigned long start = millis();
  while (millis() - start < 50) {
    int v = analogReadMilliVolts(MIC_PIN);
    if (v < lo) lo = v;
    if (v > hi) hi = v;
  }
  return hi - lo;
}

void setup() {
  Serial.begin(115200);
  pinMode(LOW_LED, OUTPUT);
  pinMode(HIGH_LED, OUTPUT);
}

void loop() {
  int level = peakToPeakMv();
  digitalWrite(LOW_LED, level >= LOW_LEVEL ? HIGH : LOW);
  digitalWrite(HIGH_LED, level >= HIGH_LEVEL ? HIGH : LOW);

  Serial.print("sound swing (mV): ");
  Serial.println(level);
}
