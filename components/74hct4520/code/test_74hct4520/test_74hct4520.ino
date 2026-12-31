// 74HCT4520 counter 1
// Counts rising edges on 1CP (1E HIGH); the 4 bits are read LSB first.
// 
// CLK on D2. Count bits (LSB first) on D3, D4, D5, D6.
const int CLK_PIN = 2;
const int BIT_PIN[4] = {3, 4, 5, 6};

void setup() {
  Serial.begin(9600);
  pinMode(CLK_PIN, OUTPUT);
  digitalWrite(CLK_PIN, LOW);
  for (int i = 0; i < 4; i++) pinMode(BIT_PIN[i], INPUT);
}

int read_count() {
  int v = 0;
  for (int i = 0; i < 4; i++) v |= digitalRead(BIT_PIN[i]) << i;
  return v;
}

void loop() {
  for (int k = 0; k < 16; k++) {
    digitalWrite(CLK_PIN, LOW);     // idle level
    delay(2);
    digitalWrite(CLK_PIN, HIGH);     // rising edge counts
    delay(2);
    Serial.print("count "); Serial.println(read_count());
  }
  delay(2000);
}
