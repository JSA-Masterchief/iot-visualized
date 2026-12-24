// Grove PIR motion sensor on D2. The module drives D2 HIGH while it sees movement.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used).

const int PIR_PIN = 2;

void setup() {
  pinMode(PIR_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  if (digitalRead(PIR_PIN) == HIGH) {
    Serial.println("motion");
  } else {
    Serial.println("still");
  }
  delay(200);
}
