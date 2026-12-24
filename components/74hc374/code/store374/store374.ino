// 74HC374: store the level on D2 into flip-flop 1 with a clock pulse on D3, read 1Q back on D4.
// Wiring: 1D -> D2, CLK -> D3, 1Q -> D4, OE -> GND, VCC -> 5V, GND -> GND

void setup() {
  pinMode(2, OUTPUT); pinMode(3, OUTPUT); pinMode(4, INPUT);
  digitalWrite(3, LOW);
  Serial.begin(9600);
}

void store(int v) {
  digitalWrite(2, v);
  digitalWrite(3, HIGH); delayMicroseconds(5); digitalWrite(3, LOW);   // rising edge captures D
}

void loop() {
  store(HIGH); digitalWrite(2, LOW);    // change D afterwards: Q keeps the stored value
  Serial.print("stored 1, D now 0 -> Q = "); Serial.println(digitalRead(4));
  delay(1000);
  store(LOW); digitalWrite(2, HIGH);
  Serial.print("stored 0, D now 1 -> Q = "); Serial.println(digitalRead(4));
  delay(1000);
}
