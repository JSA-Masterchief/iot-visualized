// 74ALS640B inverting transceiver: bit 1 only
// Wiring: DIR -> D2, A1 -> D3, B1 -> D4, OE tied LOW (enabled), VCC -> 5V, GND -> GND.
// DIR = pin 1 (D2), A1 = pin 2 (D3), B1 = pin 18 (D4), OE = pin 19 tied LOW (enabled). The printed B value is the inverse of A.
const int DIR_PIN = 2;
const int A_PIN = 3;
const int B_PIN = 4;

void setup() {
  Serial.begin(9600);
  pinMode(DIR_PIN, OUTPUT);
}

void loop() {
  // DIR HIGH: A to B. The Uno drives the A side and reads the B side.
  digitalWrite(DIR_PIN, HIGH);
  pinMode(B_PIN, INPUT);
  pinMode(A_PIN, OUTPUT);
  for (int v = 0; v < 2; v++) {
    digitalWrite(A_PIN, v);
    delay(5);
    Serial.print("A to B: A=");
    Serial.print(v);
    Serial.print(" B=");
    Serial.println(digitalRead(B_PIN));
  }
  // DIR LOW: B to A. The Uno drives the B side and reads the A side.
  digitalWrite(DIR_PIN, LOW);
  pinMode(A_PIN, INPUT);
  pinMode(B_PIN, OUTPUT);
  for (int v = 0; v < 2; v++) {
    digitalWrite(B_PIN, v);
    delay(5);
    Serial.print("B to A: B=");
    Serial.print(v);
    Serial.print(" A=");
    Serial.println(digitalRead(A_PIN));
  }
  Serial.println();
  delay(2000);
}
