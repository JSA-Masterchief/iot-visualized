// LM2903 comparator 1: IN1- is held at GND, IN1+ is a potentiometer wiper on A0.
// Wiring: 1OUT (pin 1) -> D2 with a 10 kOhm pull-up to 5V, 1IN- (pin 2) -> GND,
//         1IN+ (pin 3) -> A0 (potentiometer wiper), 2IN+/2IN-/2OUT left unconnected (or tied to GND),
//         VCC (pin 8) -> 5V, GND (pin 4) -> GND.
// With this wiring the output goes HIGH when the wiper is above 0 V.

const int OUT_PIN = 2;

void setup() {
  pinMode(OUT_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  int level = analogRead(A0);
  Serial.print("wiper=");
  Serial.print(level);
  Serial.print("  comparator=");
  Serial.println(digitalRead(OUT_PIN) ? "HIGH" : "LOW");
  delay(300);
}
