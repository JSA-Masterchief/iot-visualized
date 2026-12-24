// 74HC4094: shift a byte in on DATA and copy it to the outputs with STROBE.
// Wiring: DATA (pin 2) <- D2, CP (3) <- D3, STROBE (1) <- D4, Q0 (4) -> D5 (read),
//         OE (15): tie per the datasheet function table, VCC (16) -> 5V, GND (8) -> GND.

const int DATA = 2, CP = 3, STROBE = 4, Q0 = 5;

void setup() {
  pinMode(DATA, OUTPUT);
  pinMode(CP, OUTPUT);
  pinMode(STROBE, OUTPUT);
  pinMode(Q0, INPUT);
  digitalWrite(STROBE, LOW);
  Serial.begin(9600);
}

void loop() {
  for (int i = 7; i >= 0; i--) {         // most significant bit first
    digitalWrite(DATA, (0xA5 >> i) & 1);
    digitalWrite(CP, HIGH); delayMicroseconds(10);
    digitalWrite(CP, LOW);  delayMicroseconds(10);
  }
  digitalWrite(STROBE, HIGH);            // copy to outputs
  delayMicroseconds(10);
  digitalWrite(STROBE, LOW);
  Serial.print("Q0 after strobe = ");
  Serial.println(digitalRead(Q0));
  delay(1000);
}
