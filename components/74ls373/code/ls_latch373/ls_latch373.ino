// 74LS373 octal transparent latch, used with two bits.
// Data on 1D (D2) and 2D (D3); latch enable C (pin 11) on D4; outputs 1Q (pin 2) on D5 and 2Q (pin 5) on D6.
// OC (pin 1) is tied to GND so the outputs are on.
// While C is high the outputs follow D. When C falls, the outputs hold the last value even if D changes.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, OUTPUT);
  pinMode(5, INPUT);
  pinMode(6, INPUT);
}

void loop() {
  digitalWrite(4, HIGH);            // transparent
  digitalWrite(2, HIGH);
  digitalWrite(3, LOW);
  delay(5);
  Serial.print("transparent: 1Q="); Serial.print(digitalRead(5));
  Serial.print(" 2Q="); Serial.println(digitalRead(6));

  digitalWrite(4, LOW);             // latch closes
  delay(5);
  digitalWrite(2, LOW);             // change the data while latched
  digitalWrite(3, HIGH);
  delay(5);
  Serial.print("latched:     1Q="); Serial.print(digitalRead(5));
  Serial.print(" 2Q="); Serial.println(digitalRead(6));
  Serial.println();
  delay(1500);
}
