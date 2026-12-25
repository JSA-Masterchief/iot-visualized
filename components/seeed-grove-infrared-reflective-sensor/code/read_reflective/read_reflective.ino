// Grove infrared reflective sensor on D2 (the wiki's demo pin).
// The wiki: SIG goes LOW when light reflects back from a surface close in front of the sensor, HIGH otherwise.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used).

const int IR_PIN = 2;

void setup() {
  pinMode(IR_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  if (digitalRead(IR_PIN) == LOW) {
    Serial.println("object detected");
  } else {
    Serial.println("nothing close");
  }
  delay(100);
}
