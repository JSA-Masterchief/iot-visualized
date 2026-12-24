// Grove touch sensor on D2. The output goes HIGH while a finger is on or close to the pad (wiki).
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used).

const int TOUCH_PIN = 2;

void setup() {
  pinMode(TOUCH_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  if (digitalRead(TOUCH_PIN) == HIGH) {
    Serial.println("touched");
  } else {
    Serial.println("not touched");
  }
  delay(100);
}
