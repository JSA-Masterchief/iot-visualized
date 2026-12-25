// 74HCT04: two of the six inverters. Input 1A (pin 1) <- D2, output 1Y (pin 2) -> D3.
// Input 2A (pin 3) <- D4, output 2Y (pin 4) -> D5. The unused inputs are tied LOW.
// Wiring: 1A (1) <- D2, 1Y (2) -> D3, 2A (3) <- D4, 2Y (4) -> D5, 3A, 4A, 5A, 6A -> GND,
//         VCC (14) -> 5V, GND (7) -> GND.

void setup() {
  pinMode(2, OUTPUT);
  pinMode(3, INPUT);
  pinMode(4, OUTPUT);
  pinMode(5, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int level = 0; level <= 1; level++) {
    digitalWrite(2, level);
    digitalWrite(4, !level);
    delay(10);
    Serial.print("1A = ");
    Serial.print(level);
    Serial.print(" -> 1Y = ");
    Serial.print(digitalRead(3));
    Serial.print("   2A = ");
    Serial.print(!level);
    Serial.print(" -> 2Y = ");
    Serial.println(digitalRead(5));
    delay(1000);
  }
}
