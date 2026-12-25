// CD4021B 8-stage shift register in serial mode. PARALLEL/SERIAL (pin 9) tied LOW on D4.
// SERIAL IN (pin 11) on D2, CLOCK (pin 10) on D3, Q8 (pin 3) read on D4 after the switch to input.
// Parallel inputs P1..P8 are tied low on the board.
// Test: shift the bits 1,0,1,1,0,0,1,0 in. Q8 shows each bit 8 clocks later.

const int SER_PIN = 2;
const int CLK_PIN = 3;
const int Q8_PIN = 4;

void setup() {
  pinMode(SER_PIN, OUTPUT);
  pinMode(CLK_PIN, OUTPUT);
  digitalWrite(CLK_PIN, LOW);
  pinMode(Q8_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  int bits[8] = {1, 0, 1, 1, 0, 0, 1, 0};
  for (int k = 0; k < 16; k++) {
    digitalWrite(SER_PIN, bits[k % 8]);
    digitalWrite(CLK_PIN, HIGH);   // rising edge shifts the register
    delay(2);
    digitalWrite(CLK_PIN, LOW);
    delay(2);
    Serial.print("clock ");
    Serial.print(k + 1);
    Serial.print("  sent ");
    Serial.print(bits[k % 8]);
    Serial.print("  Q8 = ");
    Serial.println(digitalRead(Q8_PIN));
  }
  delay(3000);
}
