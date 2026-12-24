// 74HC74 as a divide-by-two: Q toggles on every clock pulse from pin 7.
// Wiring: 1CLK <- D7, 1D <- 1Q(inverted), 1PRE and 1CLR -> 5V, 1Q -> D2, VCC -> 5V, GND -> GND

void setup() {
  pinMode(7, OUTPUT); pinMode(2, INPUT);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(7, HIGH); delay(1); digitalWrite(7, LOW);
  Serial.print("Q = "); Serial.println(digitalRead(2));   // alternates 0, 1, 0, 1 ...
  delay(400);
}
