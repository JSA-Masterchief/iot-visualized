// A bare ATmega328P with a 16 MHz crystal behaves like an Uno, so normal sketches work.
// Wiring: VCC + AVCC -> 5V, both GND -> GND, 16 MHz crystal on pins 9/10 with 22 pF to GND,
//         10 kOhm from RESET to 5V, LED + 1 kOhm on pin 19 (D13)

void setup() {
  pinMode(13, OUTPUT);        // physical pin 19 (PB5)
}

void loop() {
  digitalWrite(13, HIGH); delay(500);
  digitalWrite(13, LOW);  delay(500);
}
