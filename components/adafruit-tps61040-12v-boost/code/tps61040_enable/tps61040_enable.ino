// Switch the TPS61040 12V boost on and off from a pin, once a second. Measure the 12V pin against G with a multimeter.
// Wiring: In -> 5V, G -> GND, En -> D2. Pulling En low disables the output.
// The board gives only about 40mA at 12V: do not use it for motors or solenoids.

const int PIN_EN = 2;

void setup() {
  pinMode(PIN_EN, OUTPUT);
}

void loop() {
  digitalWrite(PIN_EN, HIGH);
  delay(1000);
  digitalWrite(PIN_EN, LOW);
  delay(1000);
}
