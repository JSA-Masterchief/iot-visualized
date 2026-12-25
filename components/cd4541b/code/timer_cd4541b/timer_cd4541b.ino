// CD4541B programmable timer, internal RC oscillator.
// RTC = 10 kOhm, CTC = 10 nF, RS = 20 kOhm (Figure 2 network, off-board).
// f_osc = 1 / (2.3 x 10k x 10n) = about 4348 Hz (inside the 1 kHz to 100 kHz range).
// A = 0 and B = 1 selects stage 10 (divide by 1024), so the output is about 4.25 Hz.
// MODE = 1 (continuous square wave), Q/Q select = 0, AUTO RESET = 0, MASTER RESET = 0.
// OUTPUT (pin 8) read on D2.

const int OUT_PIN = 2;
const float RTC_OHM = 10000.0;
const float CTC_F = 10e-9;

void setup() {
  pinMode(OUT_PIN, INPUT);
  Serial.begin(9600);
  float fosc = 1.0 / (2.3 * RTC_OHM * CTC_F);
  Serial.print("expected oscillator Hz: ");
  Serial.println(fosc);
  Serial.print("expected output Hz (divide by 1024): ");
  Serial.println(fosc / 1024.0);
}

void loop() {
  unsigned long edges = 0;
  int last = digitalRead(OUT_PIN);
  unsigned long t0 = millis();
  while (millis() - t0 < 5000) {
    int now = digitalRead(OUT_PIN);
    if (now == HIGH && last == LOW) edges++;
    last = now;
  }
  Serial.print("measured output Hz: ");
  Serial.println(edges / 5.0);
}
