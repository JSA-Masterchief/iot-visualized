// 74HCT280 9-bit parity generator/checker. Inputs I0..I8 on D2..D10 (pin 3 is not connected).
// SE (sum even, pin 5) on D11 is HIGH when an even number of inputs is HIGH; SO (sum odd, pin 6) on D12 is the opposite.
// The sketch raises 0, 1, 2 ... 9 inputs in turn and checks both outputs.
const int IN_PIN[9] = {2, 3, 4, 5, 6, 7, 8, 9, 10};
const int SE_PIN = 11, SO_PIN = 12;

void setup() {
  Serial.begin(9600);
  for (int i = 0; i < 9; i++) pinMode(IN_PIN[i], OUTPUT);
  pinMode(SE_PIN, INPUT);
  pinMode(SO_PIN, INPUT);
}

void loop() {
  for (int k = 0; k <= 9; k++) {
    for (int i = 0; i < 9; i++) digitalWrite(IN_PIN[i], i < k ? HIGH : LOW);
    delay(5);
    int se = digitalRead(SE_PIN), so = digitalRead(SO_PIN);
    int even = (k % 2 == 0);
    Serial.print(k); Serial.print(" inputs HIGH -> SE="); Serial.print(se);
    Serial.print(" SO="); Serial.print(so);
    Serial.println((se == even && so == !even) ? "  ok" : "  MISMATCH");
  }
  delay(3000);
}
