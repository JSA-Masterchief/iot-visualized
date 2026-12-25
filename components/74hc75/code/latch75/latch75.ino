// 74HC75: latch 1, bit 0. Enable HIGH: Q follows D. Enable LOW: Q holds.
// Wiring: 1D0 (pin 2) -> D2, 1E (pin 13) -> D3, 1Q0 (pin 16) -> D4, 1D1 (pin 3) -> GND, 2E (pin 4) -> 5V,
// 2D0 (pin 6) and 2D1 (pin 7) -> GND, VCC (pin 5) -> 5V, GND (pin 12) -> GND.
// Expected: D=1 with E=1 gives Q=1; E=0 then D=0 keeps Q=1; E=1 then gives Q=0.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, INPUT);
  digitalWrite(2, HIGH);
  digitalWrite(3, HIGH);        // transparent: Q = 1
  delay(5);
  Serial.print("E=1 D=1 Q="); Serial.println(digitalRead(4));
  digitalWrite(3, LOW);         // hold
  digitalWrite(2, LOW);         // D changes to 0, Q must not change
  delay(5);
  Serial.print("E=0 D=0 Q="); Serial.println(digitalRead(4));
  digitalWrite(3, HIGH);        // transparent again: Q = 0
  delay(5);
  Serial.print("E=1 D=0 Q="); Serial.println(digitalRead(4));
}

void loop() {}
