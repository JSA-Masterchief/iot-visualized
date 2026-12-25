// Print the TLC556 output (1OUT, pin 5) on D2 every 300 ms.
// Wiring: VDD (pin 14) -> 5V, GND (pin 7) -> GND, 1OUT (pin 5) -> D2, 1RESET (pin 4) tied to VDD.
// The timing network (resistors and a capacitor on THRES, TRIG, CONT and DISCH) is not on the board.
// Without it the output stays at one level, so this sketch shows a steady level until you add the RC parts.

void setup() {
  Serial.begin(9600);
  pinMode(2, INPUT);
}

void loop() {
  Serial.println(digitalRead(2) ? "1OUT high" : "1OUT low");
  delay(300);
}
