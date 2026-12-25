// 74HCT240: group 1 is enabled (1OE tied LOW). 1A1 is inverted to 1Y1. Group 2 is disabled (2OE tied HIGH).
// Wiring: 1A1 (pin 2) -> D2, 1Y1 (pin 18) -> D3, 1OE (pin 1) -> GND, 2OE (pin 19) -> 5V, other inputs tied LOW, VCC -> 5V, GND -> GND.
// Expected: A=0 gives Y=1, A=1 gives Y=0.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, INPUT);
  for (int a = 0; a < 2; a++) {
    digitalWrite(2, a);
    delay(5);
    Serial.print("A="); Serial.print(a);
    Serial.print("  Y="); Serial.println(digitalRead(3));
  }
}

void loop() {}
