// 74HC280: send the numbers 0..7 on I0..I2 (the other six inputs tied LOW) and show even/odd parity.
// Wiring: I0 (8) <- D2, I1 (9) <- D3, I2 (10) <- D4, I3 (11), I4 (12), I5 (13), I6 (1), I7 (2), I8 (4) -> GND,
//         SigmaE (5) -> D5 (read), SigmaO (6) -> D6 (read), VCC (14) -> 5V, GND (7) -> GND.
// The reading should be: an even count of HIGH bits gives SigmaE HIGH, an odd count gives SigmaO HIGH.

const int BIT_PINS[3] = {2, 3, 4};
const int SE_PIN = 5, SO_PIN = 6;

void setup() {
  for (int i = 0; i < 3; i++) pinMode(BIT_PINS[i], OUTPUT);
  pinMode(SE_PIN, INPUT);
  pinMode(SO_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int n = 0; n < 8; n++) {
    for (int i = 0; i < 3; i++) digitalWrite(BIT_PINS[i], (n >> i) & 1);
    delay(10);
    Serial.print("ones in ");
    Serial.print(n);
    Serial.print(" -> even=");
    Serial.print(digitalRead(SE_PIN));
    Serial.print(" odd=");
    Serial.println(digitalRead(SO_PIN));
    delay(700);
  }
  delay(1000);
}
