// 74ALS30A 8-input NAND: A = pin 1 (D2), B = pin 2 (D3), Y = pin 8 (D4).
// Pins C to H (3, 4, 5, 6, 11, 12) are tied HIGH on the board, so Y = NOT (A AND B).
const int A_PIN = 2;
const int B_PIN = 3;
const int Y_PIN = 4;

void setup() {
  Serial.begin(9600);
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  pinMode(Y_PIN, INPUT);
}

void loop() {
  for (int v = 0; v < 4; v++) {
    int a = (v >> 1) & 1;
    int b = v & 1;
    digitalWrite(A_PIN, a);
    digitalWrite(B_PIN, b);
    delay(5);
    Serial.print("A=");
    Serial.print(a);
    Serial.print(" B=");
    Serial.print(b);
    Serial.print(" -> Y=");
    Serial.println(digitalRead(Y_PIN));
  }
  Serial.println();
  delay(2000);
}
