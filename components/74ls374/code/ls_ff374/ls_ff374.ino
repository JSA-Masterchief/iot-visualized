// 74LS374 octal D flip-flop, used with two bits.
// Data on 1D (D2) and 2D (D3); CLK (pin 11) on D4; outputs 1Q (pin 2) on D5 and 2Q (pin 5) on D6; OC (pin 1) tied to GND.
// Q takes the D value on each rising edge of CLK. Changing D without an edge changes nothing.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, OUTPUT);
  pinMode(5, INPUT);
  pinMode(6, INPUT);
  digitalWrite(4, LOW);
}

void loop() {
  digitalWrite(2, HIGH); digitalWrite(3, LOW);
  digitalWrite(4, HIGH); delayMicroseconds(10); digitalWrite(4, LOW);   // rising edge
  delay(5);
  Serial.print("after edge, D=10: 1Q="); Serial.print(digitalRead(5));
  Serial.print(" 2Q="); Serial.println(digitalRead(6));

  digitalWrite(2, LOW); digitalWrite(3, HIGH);                            // change D, no edge
  delay(5);
  Serial.print("D changed, no edge: 1Q="); Serial.print(digitalRead(5));
  Serial.print(" 2Q="); Serial.println(digitalRead(6));

  digitalWrite(4, HIGH); delayMicroseconds(10); digitalWrite(4, LOW);   // rising edge
  delay(5);
  Serial.print("after edge, D=01: 1Q="); Serial.print(digitalRead(5));
  Serial.print(" 2Q="); Serial.println(digitalRead(6));
  Serial.println();
  delay(1500);
}
