// SparkFun TXB0104 level translator: send a 5 V signal out of the 3.3 V side, no library.
// Wiring: VccA -> 3V3, VccB -> 5V, GND -> GND, B1 -> D2. The signal on D2 (5 V) appears on A1 at 3.3 V.
// Direction is sensed automatically, so the same pins carry signals either way (product page).

void setup() {
  pinMode(2, OUTPUT);
}

void loop() {
  digitalWrite(2, HIGH);
  delay(500);
  digitalWrite(2, LOW);
  delay(500);
}
