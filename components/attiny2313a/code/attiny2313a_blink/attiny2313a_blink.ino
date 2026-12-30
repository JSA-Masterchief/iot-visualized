// ATtiny2313A: blink
// Blink an LED. PB0 (physical pin 12) drives the LED. PIN_PB0 is ATTinyCore's name for it.
// Wiring: VCC -> 5V, GND -> GND, LED + 330 Ohm resistor on the pin named above, a 10 kOhm pull-up from RESET to VCC.
// The chip needs a bootloader or an ISP programmer (ISP programmer via ATTinyCore).

const int LED = PIN_PB0;

void setup() {
  pinMode(LED, OUTPUT);
}

void loop() {
  digitalWrite(LED, HIGH);
  delay(500);
  digitalWrite(LED, LOW);
  delay(500);
}
