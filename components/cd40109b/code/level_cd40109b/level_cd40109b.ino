// CD40109B quad level shifter. Enables are tied HIGH, so each output follows its input.
// Inputs A, B, C, D on D2..D5. Outputs E, F, G, H are read on D6..D9.
// VCC and VDD are both on the Uno 5 V rail here, so the part acts as a buffer.

const int IN_PIN[4] = {2, 3, 4, 5};    // A, B, C, D
const int OUT_PIN[4] = {6, 7, 8, 9};   // E (from A), F (from B), G (from C), H (from D)

void setup() {
  for (int i = 0; i < 4; i++) {
    pinMode(IN_PIN[i], OUTPUT);
    pinMode(OUT_PIN[i], INPUT);
  }
  Serial.begin(9600);
}

void loop() {
  for (int pattern = 0; pattern < 16; pattern++) {
    for (int i = 0; i < 4; i++) {
      digitalWrite(IN_PIN[i], (pattern >> i) & 1);
    }
    delay(5);
    Serial.print("in ABCD = ");
    for (int i = 0; i < 4; i++) Serial.print((pattern >> i) & 1);
    Serial.print("  out EFGH = ");
    for (int i = 0; i < 4; i++) Serial.print(digitalRead(OUT_PIN[i]));
    Serial.println();
    delay(500);
  }
  delay(2000);
}
