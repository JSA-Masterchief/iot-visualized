// Grove collision sensor on D2. The wiki: the output sends a LOW pulse when a collision or vibration is detected.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used). The LED on pin 13 shows each hit.

const int COLLISION_PIN = 2;
const int LED_PIN = 13;

void setup() {
  pinMode(COLLISION_PIN, INPUT);
  pinMode(LED_PIN, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  if (digitalRead(COLLISION_PIN) == LOW) {
    digitalWrite(LED_PIN, HIGH);
    Serial.println("collision");
    delay(500);
  } else {
    digitalWrite(LED_PIN, LOW);
  }
  delay(10);
}
