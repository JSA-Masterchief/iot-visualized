// TLC5615 10-bit DAC sweep. Bit-bangs the 12-bit frame (10 data bits, then 2 sub-LSB bits), MSB first.
// DIN (pin 1) on D11, SCLK (pin 2) on D13, CS (pin 3) on D10. REFIN at 2.5 V gives a 0 to 5 V output.
const int DIN_PIN = 11;
const int SCLK_PIN = 13;
const int CS_PIN = 10;

void writeDac(unsigned int code10) {
  unsigned int word12 = (code10 & 0x3FF) << 2;   // 10 data bits, then 2 sub-LSB bits
  digitalWrite(CS_PIN, LOW);
  for (int b = 11; b >= 0; b--) {
    digitalWrite(DIN_PIN, (word12 >> b) & 1);
    digitalWrite(SCLK_PIN, HIGH);
    digitalWrite(SCLK_PIN, LOW);
  }
  digitalWrite(CS_PIN, HIGH);                     // rising edge of CS latches the word
}

void setup() {
  Serial.begin(9600);
  pinMode(DIN_PIN, OUTPUT);
  pinMode(SCLK_PIN, OUTPUT);
  pinMode(CS_PIN, OUTPUT);
  digitalWrite(CS_PIN, HIGH);
  digitalWrite(SCLK_PIN, LOW);
}

void loop() {
  for (unsigned int c = 0; c < 1024; c += 64) {
    writeDac(c);
    float expected = 2.0 * 2.5 * c / 1024.0;      // Vout = 2 x REFIN x code / 1024
    Serial.print("code ");
    Serial.print(c);
    Serial.print(" -> expected ");
    Serial.print(expected, 2);
    Serial.println(" V");
    delay(500);
  }
}
