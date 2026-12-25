// CD4050B: pass two signals through the buffers. Input A (pin 3) <- D2, output G (pin 2) -> D3.
// Input B (pin 5) <- D4, output H (pin 4) -> D5. The output follows the input (non-inverting).
// Wiring: A (3) <- D2, G (2) -> D3, B (5) <- D4, H (4) -> D5, C (7), D (9), E (11), F (14) -> GND,
//         VCC (1) -> 5V, VSS (8) -> GND.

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
    Serial.print("A = ");
    Serial.print(level);
    Serial.print("  G = ");
    Serial.print(digitalRead(3));
    Serial.print("   B = ");
    Serial.print(!level);
    Serial.print("  H = ");
    Serial.println(digitalRead(5));
    delay(1000);
  }
}
