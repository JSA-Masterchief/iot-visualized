// A 1 MOhm resistor from D7 charges the 100 nF cap on A0: tau = R x C = 0.1 s.
// Wiring: lead 1 -> A0 directly and lead 1 -> D7 through 1 MOhm; lead 2 -> GND.
void setup() {
  Serial.begin(9600);
  pinMode(7, OUTPUT);
}

void loop() {
  digitalWrite(7, LOW);
  delay(500);                        // let the capacitor discharge
  digitalWrite(7, HIGH);
  delay(100);                        // one time constant
  int raw = analogRead(A0);
  Serial.print("after 0.1 s: ");
  Serial.print(raw * 5.0 / 1023.0, 2);
  Serial.println(" V (about 3.2 V expected)");
}
