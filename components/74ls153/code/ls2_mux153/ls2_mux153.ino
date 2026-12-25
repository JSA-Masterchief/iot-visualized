// 74LS153, first half: data on 1C0..1C3, select on A (low bit) and B (high bit), strobe 1G active LOW.
// Wiring: 1C0 -> D4, 1C1 -> D5, 1C2 -> D6, 1C3 -> D7, A -> D2, B -> D3, 1G -> D9 (held LOW = enabled),
// 1Y -> D8. Second half: 2G tied to 5V (off), 2C0..2C3 tied to GND.
// The data is fixed at 1,0,1,0 (1C0=1, 1C1=0, 1C2=1, 1C3=0) and the select walks 0..3.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT); pinMode(3, OUTPUT);
  pinMode(4, OUTPUT); pinMode(5, OUTPUT); pinMode(6, OUTPUT); pinMode(7, OUTPUT);
  pinMode(9, OUTPUT);
  digitalWrite(9, LOW);   // strobe 1G active: data passes
  pinMode(8, INPUT);
  digitalWrite(4, HIGH); digitalWrite(5, LOW); digitalWrite(6, HIGH); digitalWrite(7, LOW);
}

void loop() {
  for (int sel = 0; sel < 4; sel++) {
    digitalWrite(2, sel & 1);
    digitalWrite(3, (sel >> 1) & 1);
    delay(5);
    Serial.print("sel="); Serial.print(sel);
    Serial.print(" -> 1Y="); Serial.println(digitalRead(8));
  }
  Serial.println();
  delay(2000);
}
