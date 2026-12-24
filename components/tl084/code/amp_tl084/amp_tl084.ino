// TL084 amplifier 1 as a voltage follower.
// Wiring: VCC+ (pin 4) -> +9 V, VCC- (pin 11) -> GND, 1IN+ (pin 3) -> the signal,
//         1IN- (pin 2) -> 1OUT (pin 1) (feedback), 1OUT (pin 1) -> A0 through 10 kOhm.

const int OUT_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(OUT_PIN);
  Serial.print("follower output V: ");
  Serial.println(raw * 5.0 / 1023.0, 3);
  delay(200);
}
