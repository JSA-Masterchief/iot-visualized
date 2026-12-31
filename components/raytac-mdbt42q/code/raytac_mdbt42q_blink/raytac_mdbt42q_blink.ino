// Raytac MDBT42Q (nRF52832 Bluetooth LE module): blink LED_BUILTIN. A bare nRF52832 module has no LED: this compiles for the Adafruit core's Feather nRF52832.
// On your own board, wire an LED with a 330 ohm resistor to the nRF52832 GPIO you choose and change LED_PIN.
// This is a 1.7 V to 3.6 V part (see the datasheet): never connect it to a 5 V Uno.
const int LED_PIN = LED_BUILTIN;

void setup() {
  pinMode(LED_PIN, OUTPUT);
}

void loop() {
  digitalWrite(LED_PIN, HIGH);
  delay(500);
  digitalWrite(LED_PIN, LOW);
  delay(500);
}
