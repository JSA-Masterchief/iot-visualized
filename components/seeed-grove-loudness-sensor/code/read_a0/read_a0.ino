// Print the Grove loudness sensor's analog output from A0 (0 to 1023) about 5 times a second.
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0 (NC not used). Clap or blow near it and the number rises.

const int LOUD_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  Serial.println(analogRead(LOUD_PIN));
  delay(200);
}
