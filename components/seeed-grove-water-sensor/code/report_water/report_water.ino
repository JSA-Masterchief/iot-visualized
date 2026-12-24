// Grove water sensor on D2. The wiki: the signal reads LOW when there is water on the bare wires, HIGH otherwise.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used).

const int WATER_PIN = 2;

void setup() {
  pinMode(WATER_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  if (digitalRead(WATER_PIN) == LOW) {
    Serial.println("water detected");
  } else {
    Serial.println("dry");
  }
  delay(500);
}
