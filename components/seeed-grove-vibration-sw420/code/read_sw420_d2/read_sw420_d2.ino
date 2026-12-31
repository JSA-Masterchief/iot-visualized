// Read the Grove vibration sensor (SW-420) on D2 and print a message when it is shaken or tilted.
// The wiki: digital output, responds to vibration and tilt. It is a switch, so the loop waits between reads.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used).
const int SW_PIN = 2;

void setup() {
  Serial.begin(9600);
  pinMode(SW_PIN, INPUT);
}

void loop() {
  if (digitalRead(SW_PIN) == HIGH) {
    Serial.println("vibration or tilt");
    delay(500);
  }
  delay(20);
}
