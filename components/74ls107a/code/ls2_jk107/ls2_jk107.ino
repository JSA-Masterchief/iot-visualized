// 74LS107A, flip-flop 1 in toggle mode: J = K = HIGH, clock on the falling edge.
// Wiring: 1J -> 5V, 1K -> 5V, 1CLK -> D2, 1CLR -> D3, 1Q -> D4, 1QB unconnected.
// Second flip-flop: 2J, 2K -> GND (hold), 2CLK -> GND, 2CLR -> 5V, outputs unconnected.
// Each falling edge on D2 should flip the output on D4.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, INPUT);
  digitalWrite(2, HIGH);
  digitalWrite(3, HIGH);  // clear inactive (HIGH)
}

void loop() {
  for (int i = 0; i < 4; i++) {
    digitalWrite(2, LOW);   // falling edge
    delay(5);
    Serial.print("after falling edge: 1Q="); Serial.println(digitalRead(4));
    digitalWrite(2, HIGH);  // rising edge does nothing here
    delay(5);
  }
  digitalWrite(3, LOW);     // clear: Q forced to 0
  delay(5);
  Serial.print("after clear: 1Q="); Serial.println(digitalRead(4));
  digitalWrite(3, HIGH);
  Serial.println();
  delay(2000);
}
