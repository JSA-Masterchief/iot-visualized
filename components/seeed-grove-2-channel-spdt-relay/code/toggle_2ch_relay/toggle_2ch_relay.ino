// Toggle the two channels of the Grove 2-channel SPDT relay. SIG1 is on D2 (yellow), SIG2 on D3 (white).
// The wiki: each channel is controlled separately by its own SIG line; the coil draws about 89 mA per channel.
// Wiring: VCC -> 5V, GND -> GND, SIG1 -> D2, SIG2 -> D3. Mains on the screw terminals needs a qualified electrician.
const int SIG1_PIN = 2;
const int SIG2_PIN = 3;

void setup() {
  pinMode(SIG1_PIN, OUTPUT);
  pinMode(SIG2_PIN, OUTPUT);
  digitalWrite(SIG1_PIN, LOW);
  digitalWrite(SIG2_PIN, LOW);
}

void loop() {
  digitalWrite(SIG1_PIN, HIGH);
  delay(1000);
  digitalWrite(SIG2_PIN, HIGH);
  delay(1000);
  digitalWrite(SIG1_PIN, LOW);
  delay(1000);
  digitalWrite(SIG2_PIN, LOW);
  delay(1000);
}
