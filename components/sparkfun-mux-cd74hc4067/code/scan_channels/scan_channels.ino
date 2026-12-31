// SparkFun CD74HC4067 mux: read 16 analog sensors on one pin, no library.
// Wiring: S0..S3 -> D4..D7, SIG -> A0, VCC -> 5V, GND -> GND, EN -> GND. Sensors go on C0 to C15.

const int S[4] = {4, 5, 6, 7};

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 4; i++) pinMode(S[i], OUTPUT);
}

void loop() {
  for (int ch = 0; ch < 16; ch++) {
    for (int b = 0; b < 4; b++) digitalWrite(S[b], (ch >> b) & 1);   // S0 is the least significant bit
    delayMicroseconds(50);        // let the switch settle
    Serial.print(analogRead(A0));
    Serial.print(ch < 15 ? ", " : "\n");
  }
  delay(500);
}
