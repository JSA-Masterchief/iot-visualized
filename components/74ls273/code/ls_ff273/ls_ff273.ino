// 74LS273 octal D flip-flop, used here as a 4-bit output latch.
// Data bits go to 1D, 2D, 3D, 4D (D2..D5); CLK (pin 11) on D6; outputs 1Q..4Q (pins 2, 5, 6, 9) read on D7..D10.
// CLR (pin 1) is tied to 5V (not cleared). 5D..8D are tied to GND.
// Each rising edge of CLK copies the four data bits to the outputs.

void setup() {
  Serial.begin(9600);
  for (int p = 2; p <= 6; p++) pinMode(p, OUTPUT);
  for (int p = 7; p <= 10; p++) pinMode(p, INPUT);
  digitalWrite(6, LOW);
}

void loop() {
  for (int v = 0; v < 16; v++) {
    digitalWrite(2, v & 1);
    digitalWrite(3, (v >> 1) & 1);
    digitalWrite(4, (v >> 2) & 1);
    digitalWrite(5, (v >> 3) & 1);
    digitalWrite(6, HIGH);   // rising edge latches the data
    delayMicroseconds(10);
    digitalWrite(6, LOW);
    delay(5);
    Serial.print("D = ");
    Serial.print((v >> 3) & 1); Serial.print((v >> 2) & 1); Serial.print((v >> 1) & 1); Serial.print(v & 1);
    Serial.print("   Q = ");
    Serial.print(digitalRead(10)); Serial.print(digitalRead(9)); Serial.print(digitalRead(8)); Serial.println(digitalRead(7));
    delay(300);
  }
  Serial.println();
  delay(1000);
}
