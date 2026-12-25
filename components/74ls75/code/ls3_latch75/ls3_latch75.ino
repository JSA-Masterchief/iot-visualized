// 74LS75 4-bit latch, used with two bits.
// Data on 1D (D2) and 2D (D3); enable 1C,2C (pin 13) on D4; outputs 1Q (pin 16) on D5 and 2Q (pin 15) on D6.
// 3C,4C (pin 4), 3D and 4D are tied to GND.
// While the enable is HIGH the Q outputs follow D. When it falls they hold the value, even if D changes.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, OUTPUT);
  pinMode(5, INPUT);
  pinMode(6, INPUT);
}

void loop() {
  digitalWrite(4, HIGH);             // transparent
  digitalWrite(2, HIGH);
  digitalWrite(3, LOW);
  delay(5);
  Serial.print("transparent: 1Q="); Serial.print(digitalRead(5));
  Serial.print(" 2Q="); Serial.println(digitalRead(6));

  digitalWrite(4, LOW);              // enable falls: latch closes
  delay(5);
  digitalWrite(2, LOW);              // change the data while latched
  digitalWrite(3, HIGH);
  delay(5);
  Serial.print("latched:     1Q="); Serial.print(digitalRead(5));
  Serial.print(" 2Q="); Serial.println(digitalRead(6));
  Serial.println();
  delay(1500);
}
