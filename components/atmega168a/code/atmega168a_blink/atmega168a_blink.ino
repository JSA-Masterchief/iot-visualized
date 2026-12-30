// ATmega168A bare chip: blink
// Blink an LED. Pin 19 (PB5, Arduino pin 13) drives the LED.
// Wiring: VCC -> 5V, GND -> GND, LED + 330 Ohm resistor on the pin named above, a 10 kOhm pull-up from RESET to VCC.
// The chip needs a bootloader or an ISP programmer (Arduino as ISP).

const int LED = 13;

void setup() {
  pinMode(LED, OUTPUT);
}

void loop() {
  digitalWrite(LED, HIGH);
  delay(500);
  digitalWrite(LED, LOW);
  delay(500);
}
