// OPA2134 amplifier A as a non-inverting amplifier with gain 11 (1 + 10k / 1k).
// Wiring: V+ (pin 8) -> 9V (or 5V for a single 5 V supply), V- (pin 4) -> GND,
//         +IN A (pin 3) -> the signal, -IN A (pin 2) -> 1 kOhm to GND and 10 kOhm to OUT A (pin 1),
//         OUT A (pin 1) -> A0 through a 10 kOhm resistor (the Uno reads 0 to 5 V).
// Only apply a 9 V supply if the Uno's A0 is protected by the resistor and the signal stays within 0 to 5 V.

const int OUT_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(OUT_PIN);
  Serial.print("output V: ");
  Serial.println(raw * 5.0 / 1023.0, 3);
  delay(200);
}
