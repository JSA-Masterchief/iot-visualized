// Drive a CD4017B's clock from pin 7 to step an LED chaser.
// Wiring: CLOCK -> D7, RESET -> D6, CLOCK INHIBIT and VSS -> GND, VDD -> 5V,
//         Q0..Q9 -> 1 kOhm -> LEDs -> GND

void setup() {
  pinMode(7, OUTPUT);
  pinMode(6, OUTPUT);
  digitalWrite(6, HIGH); delay(1); digitalWrite(6, LOW);    // start at Q0
}

void loop() {
  digitalWrite(7, HIGH);
  delay(5);
  digitalWrite(7, LOW);
  delay(95);                        // ten steps per second
}
