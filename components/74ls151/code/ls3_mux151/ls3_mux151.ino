// 74LS151 8-to-1 multiplexer: step the select inputs A, B, C through 0..7 and read the output Y.
// Wiring: A (pin 11) -> D2, B (pin 10) -> D3, C (pin 9) -> D4, Y (pin 5) -> D5, G (pin 7) tied to GND (enabled).
// The data inputs are tied to a fixed pattern: D0, D2, D4, D6 to 5V and D1, D3, D5, D7 to GND.
// Expected: Y = 1 for even select numbers and 0 for odd ones.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, OUTPUT);
  pinMode(5, INPUT);
}

void loop() {
  for (int s = 0; s < 8; s++) {
    digitalWrite(2, s & 1);
    digitalWrite(3, (s >> 1) & 1);
    digitalWrite(4, (s >> 2) & 1);
    delay(5);
    Serial.print("select "); Serial.print(s);
    Serial.print(" -> Y = "); Serial.println(digitalRead(5));
  }
  Serial.println();
  delay(2000);
}
