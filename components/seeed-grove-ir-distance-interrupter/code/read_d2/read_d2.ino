// Report reflections from the Grove IR distance interrupter v1.2 on D2.
// The wiki: SIG is HIGH when reflected light is detected (a surface 7.5 to 40 cm away).
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used).

const int IR_PIN = 2;

void setup() {
  pinMode(IR_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  if (digitalRead(IR_PIN) == HIGH) {
    Serial.println("reflection");
  } else {
    Serial.println("nothing in range");
  }
  delay(100);
}
