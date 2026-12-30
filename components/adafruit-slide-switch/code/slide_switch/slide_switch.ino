// Slide switch: middle pin -> D2, left -> GND, right -> 5 V (so the input always sees a level).

void setup() {
  pinMode(2, INPUT);
  Serial.begin(9600);
}

void loop() {
  Serial.println(digitalRead(2) ? "right" : "left");
  delay(300);
}
