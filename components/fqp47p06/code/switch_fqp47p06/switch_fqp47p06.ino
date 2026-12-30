// This MOSFET is NOT wired to the Uno here.
// Connect the gate to the Uno only through a resistor, and use a suitable load and supply.

void setup() {
  Serial.begin(9600);
  Serial.println("Gate drive example: see the part's gotchas.");
}

void loop() {
  delay(5000);
}
