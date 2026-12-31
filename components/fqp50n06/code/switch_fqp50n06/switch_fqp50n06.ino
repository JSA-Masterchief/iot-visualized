// This MOSFET is NOT wired to the Uno: its on-resistance is specified at a 10 V gate drive, which an Uno pin (5 V) cannot give.
// Drive the gate from a 10 V to 12 V supply through a driver stage or gate-driver chip, then switch your load.
// The sketch only starts the serial port so the monitor stays quiet.

void setup() {
  Serial.begin(9600);
  Serial.println("Not wired to the Uno: needs a 10 V gate drive.");
}

void loop() {
  delay(5000);
}
