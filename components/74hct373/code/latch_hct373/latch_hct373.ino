// 74HCT373: latch 1. While LE is HIGH, 1Q follows 1D. When LE goes LOW, 1Q holds.
// Wiring: LE (pin 11) -> D2, 1D (pin 3) -> D3, 1Q (pin 2) -> D4, OE (pin 1) -> GND (enabled),
// 2D to 8D (pins 4, 7, 8, 13, 14, 17, 18) tied LOW, VCC (pin 20) -> 5V, GND (pin 10) -> GND.
// Expected: LE=1 with D=1 gives Q=1; LE=0 with D=0 keeps Q=1; LE=1 gives Q=0.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, INPUT);
  digitalWrite(3, HIGH);
  digitalWrite(2, HIGH);        // transparent: Q = 1
  delay(5);
  Serial.print("LE=1 D=1 Q="); Serial.println(digitalRead(4));
  digitalWrite(2, LOW);         // hold
  digitalWrite(3, LOW);         // D changes to 0, Q must not change
  delay(5);
  Serial.print("LE=0 D=0 Q="); Serial.println(digitalRead(4));
  digitalWrite(2, HIGH);        // transparent: Q = 0
  delay(5);
  Serial.print("LE=1 D=0 Q="); Serial.println(digitalRead(4));
}

void loop() {}
