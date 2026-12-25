// CMI-1295-0585T wiring: PLUS -> 5 V, MINUS -> GND.
// It sounds as soon as it has power. To switch it from a pin, put an NPN transistor
// (see the 2N2222A TO-18 entry) between MINUS and GND, with the base driven from the pin.
// This sketch only prints a message; it does not drive the buzzer.

void setup() {
  Serial.begin(9600);
  Serial.println("Buzzer is on whenever 5 V and GND are connected.");
}

void loop() {
  delay(5000);
}
