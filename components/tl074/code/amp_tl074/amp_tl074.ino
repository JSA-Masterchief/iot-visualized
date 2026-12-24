// TL074 amplifier 1 as a voltage follower (output = input).
// Wiring: VCC+ (pin 4) -> +9 V, VCC- (pin 11) -> GND (a 9 V battery, or a split supply as the datasheet allows),
//         1IN+ (pin 3) -> sensor signal (0 to 5 V), 1IN- (pin 2) -> 1OUT (pin 1) (feedback),
//         1OUT (pin 1) -> A0 through 10 kOhm (the Uno reads 0 to 5 V).
// The Uno's 5 V pin is not used for VCC+ here: check the datasheet's minimum supply before you choose one.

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
