// SparkFun 5 V buck regulator (AP63357): switch the 5 V output with the EN pin, no library.
// Wiring: EN -> D2, GND -> GND. Power the board's VIN from 6 V to 32 V; do NOT power the Uno from the board's 5 V while it is
// also on USB (two supplies fight).
// On this board the EN pin is already set by a divider from VIN (guide), so the output is on by default.
// This sketch pulls it low to switch the output off, and lets go to switch it on.

const int EN = 2;

void setup() {
  pinMode(EN, INPUT);             // let the board's divider enable the output
}

void loop() {
  pinMode(EN, OUTPUT);
  digitalWrite(EN, LOW);          // output off
  delay(3000);
  pinMode(EN, INPUT);             // output on
  delay(3000);
}
