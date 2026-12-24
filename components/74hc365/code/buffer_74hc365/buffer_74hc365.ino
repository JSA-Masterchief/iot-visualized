// 74HC365: buffer the signal on A1 (pin 2) to Y1 (pin 3), enabled by OE1 (pin 1) tied LOW.
// Wiring: OE1 (1) -> GND, A1 (2) <- D2, Y1 (3) -> D3 (read), A2 (4), A3 (6), A4..A6 (10, 12, 14) -> GND,
//         OE2 (15) -> 5V (disabled), VCC (16) -> 5V, GND (8) -> GND.

const int A1_PIN = 2;
const int Y1_PIN = 3;

void setup() {
  pinMode(A1_PIN, OUTPUT);
  pinMode(Y1_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int v = 0; v <= 1; v++) {
    digitalWrite(A1_PIN, v);
    delay(5);
    Serial.print("A1=");
    Serial.print(v);
    Serial.print("  Y1=");
    Serial.println(digitalRead(Y1_PIN));
    delay(800);
  }
}
