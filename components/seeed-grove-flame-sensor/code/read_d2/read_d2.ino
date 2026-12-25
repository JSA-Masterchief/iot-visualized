// Report the Grove flame sensor on D2. The wiki: the output is LOW when infrared (flame) is detected.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used). Turn the sensitivity pot to set the threshold.

const int FLAME_PIN = 2;

void setup() {
  pinMode(FLAME_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  if (digitalRead(FLAME_PIN) == LOW) {
    Serial.println("infrared seen");
  } else {
    Serial.println("nothing");
  }
  delay(200);
}
