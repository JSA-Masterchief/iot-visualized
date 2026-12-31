// 74HCT4094 8-bit shift-and-store register. DATA on D2, CP on D3, STROBE on D4, OE tied LOW (enabled).
// Q0..Q3 (pins 4 to 7) are read on D5..D8. The sketch shifts 0xA5 in, most significant bit first, then strobes it out.
// Q0 holds the last bit shifted in, so the low nibble 0101 (0x5) should read back.
const int DATA_PIN = 2, CP_PIN = 3, STROBE_PIN = 4;
const int Q_PIN[4] = {5, 6, 7, 8};

void setup() {
  Serial.begin(9600);
  pinMode(DATA_PIN, OUTPUT);
  pinMode(CP_PIN, OUTPUT);
  pinMode(STROBE_PIN, OUTPUT);
  digitalWrite(CP_PIN, LOW);
  digitalWrite(STROBE_PIN, LOW);
  for (int i = 0; i < 4; i++) pinMode(Q_PIN[i], INPUT);
}

void loop() {
  byte value = 0xA5;
  for (int bit = 7; bit >= 0; bit--) {
    digitalWrite(DATA_PIN, (value >> bit) & 1);
    digitalWrite(CP_PIN, HIGH);          // rising edge shifts one bit
    delay(2);
    digitalWrite(CP_PIN, LOW);
    delay(2);
  }
  digitalWrite(STROBE_PIN, HIGH);        // copy the shift register to the outputs
  delay(2);
  digitalWrite(STROBE_PIN, LOW);
  int low = 0;
  for (int i = 0; i < 4; i++) low |= digitalRead(Q_PIN[i]) << i;
  Serial.print("low nibble read back 0x"); Serial.print(low, HEX);
  Serial.println(low == 0x5 ? "  ok" : "  MISMATCH");
  delay(2000);
}
