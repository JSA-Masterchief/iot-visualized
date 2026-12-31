// Switch the TPS65131 split supply on and off from a pin, once a second.
// Wiring: VIN -> 5V, GND -> GND, EN -> D2. Measure V+ and V- against GND with a multimeter while it blinks.
// Tying EN to GND disables the converter (guide).

const int PIN_EN = 2;

void setup() {
  pinMode(PIN_EN, OUTPUT);
}

void loop() {
  digitalWrite(PIN_EN, HIGH);   // rails on
  delay(1000);
  digitalWrite(PIN_EN, LOW);    // rails off
  delay(1000);
}
