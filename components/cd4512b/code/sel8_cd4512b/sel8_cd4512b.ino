// CD4512B 8-channel data selector. Data D0..D7 on D2..D9. Address A (LSB), B, C on A0, A1, A2.
// INHIBIT (pin 10) and 3-STATE DISABLE (pin 15) are tied low on the board, so the output is enabled.
// Output (pin 14) on D10.
// Test: data pattern 10100101 (D0 = 1, D1 = 0, D2 = 1 ... D7 = 1); step the address 0..7.

const int D_PIN[8] = {2, 3, 4, 5, 6, 7, 8, 9};
const int A_PIN = A0;
const int B_PIN = A1;
const int C_PIN = A2;
const int OUT_PIN = 10;

void setup() {
  for (int i = 0; i < 8; i++) pinMode(D_PIN[i], OUTPUT);
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  pinMode(C_PIN, OUTPUT);
  pinMode(OUT_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  int data[8] = {1, 0, 1, 0, 0, 1, 0, 1};
  for (int i = 0; i < 8; i++) digitalWrite(D_PIN[i], data[i]);

  for (int addr = 0; addr < 8; addr++) {
    digitalWrite(A_PIN, addr & 1);
    digitalWrite(B_PIN, (addr >> 1) & 1);
    digitalWrite(C_PIN, (addr >> 2) & 1);
    delay(5);
    Serial.print("address ");
    Serial.print(addr);
    Serial.print(" -> output ");
    Serial.print(digitalRead(OUT_PIN));
    Serial.print(" (data bit ");
    Serial.print(data[addr]);
    Serial.println(")");
  }
  delay(2000);
}
