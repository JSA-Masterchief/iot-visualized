// 74LV165 8-bit parallel-in, serial-out shift register.
// SH/LD (active LOW load) on D2, CLK on D3, QH (serial out) on D4, parallel inputs A..D on D5..D8.
// E..H, SER and CLK INH are tied LOW. The sketch loads 0xA5 (A..D are the low nibble here) and shifts it out.
const int LD_PIN = 2, CLK_PIN = 3, QH_PIN = 4;
const int PAR_PIN[4] = {5, 6, 7, 8};   // A, B, C, D (E..H tied LOW, so only the low nibble is loaded)

void setup() {
  Serial.begin(9600);
  pinMode(LD_PIN, OUTPUT);
  pinMode(CLK_PIN, OUTPUT);
  pinMode(QH_PIN, INPUT);
  for (int i = 0; i < 4; i++) pinMode(PAR_PIN[i], OUTPUT);
  digitalWrite(CLK_PIN, LOW);
  digitalWrite(LD_PIN, HIGH);
}

void loop() {
  int nibble = 0xA;   // 1010: A = 0, B = 1, C = 0, D = 1 (A is the least significant bit)
  for (int i = 0; i < 4; i++) digitalWrite(PAR_PIN[i], (nibble >> i) & 1);
  digitalWrite(LD_PIN, LOW);      // load the parallel inputs
  delay(2);
  digitalWrite(LD_PIN, HIGH);     // shift mode
  delay(2);
  Serial.print("shifted out (QH first): ");
  for (int i = 0; i < 8; i++) {
    Serial.print(digitalRead(QH_PIN));
    digitalWrite(CLK_PIN, HIGH);  // rising edge shifts the register
    delay(2);
    digitalWrite(CLK_PIN, LOW);
    delay(2);
  }
  Serial.println();
  delay(2000);
}
