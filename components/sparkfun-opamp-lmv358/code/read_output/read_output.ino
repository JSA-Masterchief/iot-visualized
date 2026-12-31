// SparkFun OpAmp breakout (LMV358): read the amplified signal, no library.
// Wiring: VCC -> 5V, GND -> GND, Out -> A0. Feed a small signal into In. The board is set up as two stages with a total gain of 100 (product page),
// so keep the input small or the output clips at the rails.

void setup() {
  Serial.begin(9600);
}

void loop() {
  Serial.println(analogRead(A0));
  delay(100);
}
