// Unit SSR: DIN (yellow wire) turns the zero-crossing relay on when driven high.
// Wiring: Grove black to GND, red to 5V, yellow (DIN) to D6. The white wire is NC.
// The load is mains AC (docs: 220 to 250 V, 2 A max): switch it with the power off while you wire it.
const int DIN_PIN = 6;

void setup() {
  pinMode(DIN_PIN, OUTPUT);
  digitalWrite(DIN_PIN, LOW);
}

void loop() {
  digitalWrite(DIN_PIN, HIGH);   // relay on
  delay(2000);
  digitalWrite(DIN_PIN, LOW);    // relay off
  delay(2000);
}
