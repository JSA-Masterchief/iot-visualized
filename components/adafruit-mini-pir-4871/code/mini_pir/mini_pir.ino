// Mini PIR: OUT -> D2, VCC -> 5V, GND -> GND.

void setup() {
  pinMode(2, INPUT);
  Serial.begin(9600);
}

void loop() {
  Serial.println(digitalRead(2) ? "motion" : "quiet");
  delay(500);
}
