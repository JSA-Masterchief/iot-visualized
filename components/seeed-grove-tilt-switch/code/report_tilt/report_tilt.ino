// Grove tilt switch on D5. The wiki: SIG is LOW normally and goes HIGH when the module is upright.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D5 (NC not used).

const int TILT_PIN = 5;

void setup() {
  pinMode(TILT_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  if (digitalRead(TILT_PIN) == HIGH) {
    Serial.println("upright");
  } else {
    Serial.println("tilted");
  }
  delay(200);
}
