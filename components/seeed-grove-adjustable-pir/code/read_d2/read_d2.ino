// Report motion from the Grove adjustable PIR sensor on D2. The wiki: SIG goes HIGH on movement.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used). The HIGH time is set by the module's pot.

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
