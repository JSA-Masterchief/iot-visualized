// ATtiny84A: blink an LED on PA0 (physical pin 13).
// Wiring: VCC -> 5V, GND -> GND, PA0 -> 330 Ohm -> LED -> GND, RESET (pin 4) with a 10 kOhm pull-up to VCC.
// Program it with an ISP programmer through ATTinyCore (board ATtiny24/44/84(a), 8 MHz internal clock).

const int LED = PIN_PA0;

void setup() {
  pinMode(LED, OUTPUT);
}

void loop() {
  digitalWrite(LED, HIGH);
  delay(500);
  digitalWrite(LED, LOW);
  delay(500);
}
