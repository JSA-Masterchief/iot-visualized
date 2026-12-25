// 74LS157, first channel: SEL on D2, strobe G on D3 (LOW = enabled), A on D4, B on D5, output 1Y on D6.
// Wiring: SEL -> D2, G -> D3, 1A -> D4, 1B -> D5, 1Y -> D6, 2A, 2B, 3A, 3B, 4A, 4B -> GND (unused, tie LOW).
// Prints the output for each select value with A = 1 and B = 0.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT); pinMode(3, OUTPUT); pinMode(4, OUTPUT); pinMode(5, OUTPUT);
  pinMode(6, INPUT);
  digitalWrite(3, LOW);   // strobe enabled
  digitalWrite(4, HIGH);  // A input
  digitalWrite(5, LOW);   // B input
}

void loop() {
  for (int s = 0; s <= 1; s++) {
    digitalWrite(2, s);
    delay(5);
    Serial.print("SEL="); Serial.print(s);
    Serial.print("  1Y="); Serial.println(digitalRead(6));
  }
  Serial.println();
  delay(2000);
}
