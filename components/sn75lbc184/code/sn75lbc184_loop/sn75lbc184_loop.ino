// SN75LBC184 loopback test: A to A and B to B on the same bench bus (or a loop-back cable).
// D (pin 4) on D2, R (pin 1) on D3, RE (pin 2) on D4 (active low), DE (pin 3) on D5 (active high).
const int D_PIN = 2;
const int R_PIN = 3;
const int RE_PIN = 4;
const int DE_PIN = 5;

void setup() {
  Serial.begin(9600);
  pinMode(D_PIN, OUTPUT);
  pinMode(R_PIN, INPUT);
  pinMode(RE_PIN, OUTPUT);
  pinMode(DE_PIN, OUTPUT);
  digitalWrite(RE_PIN, LOW);   // receiver on
  digitalWrite(DE_PIN, LOW);   // driver off
}

void loop() {
  digitalWrite(DE_PIN, HIGH);  // driver on, so the receiver sees its own output
  digitalWrite(D_PIN, HIGH);
  delay(5);
  int one = digitalRead(R_PIN);
  digitalWrite(D_PIN, LOW);
  delay(5);
  int zero = digitalRead(R_PIN);
  digitalWrite(DE_PIN, LOW);   // driver off again
  Serial.print("sent 1 -> ");
  Serial.print(one);
  Serial.print("   sent 0 -> ");
  Serial.println(zero);
  delay(500);
}
