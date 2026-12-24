// LM339 comparator 1 as a light-level switch.
// Wiring: IN1+ (pin 7) -> LDR divider midpoint (or a potentiometer wiper on A0 for a test),
//         IN1- (pin 6) -> 2.5 V from a divider between 5V and GND (two 10 kOhm resistors),
//         OUT1 (pin 1) -> D2 with a 10 kOhm pull-up to 5V,
//         VCC (pin 3) -> 5V, GND (pin 12) -> GND.
// The sketch reads the output. Without the pull-up the input reads floating values.

const int OUT_PIN = 2;

void setup() {
  pinMode(OUT_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  bool above = digitalRead(OUT_PIN);
  Serial.print("comparator output: ");
  Serial.println(above ? "HIGH (IN1+ above IN1-)" : "LOW (IN1+ below IN1-)");
  delay(500);
}
