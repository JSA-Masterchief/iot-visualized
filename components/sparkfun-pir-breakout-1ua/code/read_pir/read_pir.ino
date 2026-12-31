// SparkFun PIR breakout: print when motion is seen, no library.
// Wiring: 3V3 -> 3V3, GND -> GND, OUT -> D2.
// OUT goes high while the PIR sees motion. Wait for the settling time after power-up before trusting it.

const int PIR = 2;

void setup() {
  Serial.begin(9600);
  pinMode(PIR, INPUT);
}

void loop() {
  Serial.println(digitalRead(PIR) ? "motion" : "quiet");
  delay(250);
}
