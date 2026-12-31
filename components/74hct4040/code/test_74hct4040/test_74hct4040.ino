// 74HCT4040 counter
// Counts falling edges on CP; Q1..Q4 are read LSB first (Q1 = bit 0).
// 
// CLK on D2. Count bits (LSB first) on D3, D4, D5, D6.
const int CLK_PIN = 2;
const int BIT_PIN[4] = {3, 4, 5, 6};

void setup() {
  Serial.begin(9600);
  pinMode(CLK_PIN, OUTPUT);
  digitalWrite(CLK_PIN, HIGH);
  for (int i = 0; i < 4; i++) pinMode(BIT_PIN[i], INPUT);
}

int read_count() {
  int v = 0;
  for (int i = 0; i < 4; i++) v |= digitalRead(BIT_PIN[i]) << i;
  return v;
}

void loop() {
  for (int k = 0; k < 16; k++) {
    digitalWrite(CLK_PIN, HIGH);     // start of the falling edge
    delay(2);
    digitalWrite(CLK_PIN, LOW);     // falling edge counts
    delay(2);
    Serial.print("count "); Serial.println(read_count());
  }
  delay(2000);
}
