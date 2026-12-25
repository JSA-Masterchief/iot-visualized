// 74ALS573C latch: latch 1 used
// Wiring: LE -> D2, D input -> D3, Q output -> D4, VCC -> 5V, GND -> GND.
// Latch 1: LE = pin 11 (D2), D = pin 2 (D3), Q = pin 19 (D4). OE is tied LOW (enabled).
const int LE_PIN = 2;
const int D_PIN = 3;
const int Q_PIN = 4;

void setup() {
  Serial.begin(9600);
  pinMode(LE_PIN, OUTPUT);
  pinMode(D_PIN, OUTPUT);
  pinMode(Q_PIN, INPUT);
  digitalWrite(LE_PIN, LOW);
}

void loop() {
  // Step 1: LE high, D = 1: the latch is transparent, Q follows D.
  digitalWrite(D_PIN, HIGH);
  digitalWrite(LE_PIN, HIGH);
  delay(5);
  Serial.print("LE high, D=1, Q=");
  Serial.println(digitalRead(Q_PIN));
  // Step 2: LE low: the latch holds. Change D to 0 and check that Q does not move.
  digitalWrite(LE_PIN, LOW);
  delay(5);
  digitalWrite(D_PIN, LOW);
  delay(5);
  Serial.print("LE low, D=0, Q still=");
  Serial.println(digitalRead(Q_PIN));
  Serial.println();
  delay(2000);
}
