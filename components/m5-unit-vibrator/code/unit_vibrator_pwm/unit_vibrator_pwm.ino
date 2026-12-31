// Unit Vibrator: drives the N20 motor from the Grove yellow wire (DIN) with PWM on D9.
// The docs recommend a PWM frequency of 10KHz; analogWrite on the Uno does not give that frequency,
// so this demo uses analogWrite only to show the duty cycle at 50 %.
// Wiring: Grove black to GND, red to 5V, yellow (DIN) to D9. The white wire is not connected.
const int DIN_PIN = 9;

void setup() {
  pinMode(DIN_PIN, OUTPUT);
}

void loop() {
  analogWrite(DIN_PIN, 128);   // about 50 % duty cycle (docs: 50%)
  delay(1000);
  analogWrite(DIN_PIN, 0);     // motor off
  delay(1000);
}
