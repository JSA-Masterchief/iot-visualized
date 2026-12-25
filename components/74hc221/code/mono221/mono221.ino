// 74HC221: monostable 1 with an external RX of 100 kOhm (pin 15 to 5V) and CX of 1 uF (pin 14 to GND).
// Pulse width = 0.7 x 100k x 1uF = about 70 ms.
// Wiring: 1B (pin 2) -> D2 (trigger on a rising edge), 1Q (pin 13) -> D4, 1A (pin 1) -> GND (A-bar held LOW so the
// B input triggers, per the truth table), 1R (pin 3) -> 5V (not reset), 2A (pin 9) -> 5V, 2B (pin 10) -> GND,
// 2R (pin 11) -> 5V, VCC -> 5V, GND -> GND. RX (pin 15 to 5V) and CX (pin 14 to GND) are external parts (see above).

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(4, INPUT);
  digitalWrite(2, LOW);
}

void loop() {
  digitalWrite(2, LOW);
  delay(10);
  unsigned long t0 = millis();
  digitalWrite(2, HIGH);           // rising edge on B starts the pulse
  while (digitalRead(4) == LOW && millis() - t0 < 500) { }
  while (digitalRead(4) == HIGH && millis() - t0 < 500) { }
  Serial.print("pulse length about ");
  Serial.print(millis() - t0);
  Serial.println(" ms (expect about 70)");
  delay(1000);
}
