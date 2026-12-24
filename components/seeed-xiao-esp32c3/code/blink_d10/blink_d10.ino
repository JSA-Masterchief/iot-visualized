// Blink an external LED on D10 once a second. The XIAO ESP32-C3 has no LED_BUILTIN (wiki).
// Wiring: D10 -> 220 ohm resistor -> LED anode (long leg); LED cathode -> GND.

void setup() {
  pinMode(D10, OUTPUT);
}

void loop() {
  digitalWrite(D10, HIGH);
  delay(1000);
  digitalWrite(D10, LOW);
  delay(1000);
}
