// No firmware: the Micro-Lipo charger is a passive charger, so there is nothing to program.
// This sketch only prints a reminder for the sketch folder and does nothing else.
// Wiring: connect a single LiPo or LiIon cell to the JST battery connector, and a USB-C cable to the USB-C jack.

void setup() {
  Serial.begin(9600);
  Serial.println("Micro-Lipo USB-C charger: no firmware needed. The charger works without a microcontroller.");
}

void loop() {
}
