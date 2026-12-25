// Grove line finder on D3. The wiki: HIGH when a black line is under the sensor, LOW when the surface is white.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D3 (NC not used).

const int LINE_PIN = 3;

void setup() {
  pinMode(LINE_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  if (digitalRead(LINE_PIN) == HIGH) {
    Serial.println("black line");
  } else {
    Serial.println("white surface");
  }
  delay(200);
}
