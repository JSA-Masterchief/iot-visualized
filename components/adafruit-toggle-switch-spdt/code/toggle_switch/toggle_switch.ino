// Toggle switch: common -> D2, lug A -> GND, lug B -> 5 V.

void setup() {
  pinMode(2, INPUT);
  Serial.begin(9600);
}

void loop() {
  Serial.println(digitalRead(2) ? "lug B side" : "lug A side");
  delay(300);
}
