// 74HC192 decade up counter: pulse CPU (pin 5) and read Q0..Q3 on D3..D6.
// Wiring: CPU (5) -> D2, CPD (4) -> 5V (unused), MR (14) -> GND, PL (11) -> 5V,
//         P0..P3 (15, 1, 10, 9) -> GND, Q0 (3) -> D3, Q1 (2) -> D4, Q2 (6) -> D5, Q3 (7) -> D6,
//         VCC (16) -> 5V, GND (8) -> GND.

const int CPU = 2;
void setup() {
  pinMode(CPU, OUTPUT);
  pinMode(3, INPUT);
  pinMode(4, INPUT);
  pinMode(5, INPUT);
  pinMode(6, INPUT);
  digitalWrite(CPU, HIGH);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(CPU, LOW);
  delay(5);
  digitalWrite(CPU, HIGH);              // rising edge counts up
  delay(5);
  int v = digitalRead(3) | (digitalRead(4) << 1) | (digitalRead(5) << 2) | (digitalRead(6) << 3);
  Serial.print("count = ");
  Serial.println(v);
  delay(500);
}
