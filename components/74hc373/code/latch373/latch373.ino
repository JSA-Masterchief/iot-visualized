// 74HC373: latch the state of D2 into 1Q, then show it holds after the input changes.
// Wiring: 1D <- D2, LE <- D3, 1Q -> D4, OE -> GND, VCC -> 5V, GND -> GND

void setup() {
  pinMode(2, OUTPUT); pinMode(3, OUTPUT); pinMode(4, INPUT);
  Serial.begin(9600);
  digitalWrite(2, HIGH); digitalWrite(3, HIGH); delay(1); digitalWrite(3, LOW);   // capture a 1
  digitalWrite(2, LOW);                                                          // input changes...
  Serial.print("1Q holds: "); Serial.println(digitalRead(4));                    // ...but 1Q stays 1
}

void loop() {}
