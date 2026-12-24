// 74HC157 channel 1: 1A is tied low, 1B tied high, so 1Y shows which input is selected.
// Wiring: A/B -> D2, G -> GND, 1A -> GND, 1B -> 5V, 1Y -> D4, VCC -> 5V, GND -> GND

void setup() {
  pinMode(2, OUTPUT); pinMode(4, INPUT);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(2, LOW);  delay(1); Serial.print("select A -> Y = "); Serial.println(digitalRead(4));
  digitalWrite(2, HIGH); delay(1); Serial.print("select B -> Y = "); Serial.println(digitalRead(4));
  delay(1000);
}
