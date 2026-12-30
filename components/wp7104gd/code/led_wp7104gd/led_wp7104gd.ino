// Blink an LED on D9 through its series resistor: on for half a second, off for half a second.
// Wiring: D9 -> 220 Ohm -> LED anode (A); LED cathode (K) -> GND.
// Keep the forward current at 20 mA or less (the sheet's DC rating is 25 to 30 mA).

const int LED_PIN = 9;

void setup() {
  pinMode(LED_PIN, OUTPUT);
}

void loop() {
  digitalWrite(LED_PIN, HIGH);
  delay(500);
  digitalWrite(LED_PIN, LOW);
  delay(500);
}
