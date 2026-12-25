// TC4420: drive the input (pin 2) with a 1 kHz square wave from D2. The driver's output (pins 6 and 7)
// swings to VDD and back, so a MOSFET gate on the output follows the input.
// Wiring: INPUT (2) <- D2, VDD (1) and VDD (8) -> 5V, GND (4) and GND (5) -> GND, NC (3) open.
// Outputs 6 and 7 go to the gate of the external MOSFET (not in this wiring list).

const int IN_PIN = 2;

void setup() {
  pinMode(IN_PIN, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(IN_PIN, HIGH);
  delayMicroseconds(500);
  digitalWrite(IN_PIN, LOW);
  delayMicroseconds(500);
}
