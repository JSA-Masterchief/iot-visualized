// 74HC563: latch 1. While LE is HIGH, 1QN (inverted) follows NOT 1D. When LE goes LOW, it holds.
// Wiring: LE (pin 11) -> D2, 1D (pin 2) -> D3, 1QN (pin 19) -> D4, OE (pin 1) -> GND (enabled),
// 2D to 8D (pins 3 to 9) tied LOW, VCC (pin 20) -> 5V, GND (pin 10) -> GND.
// Expected: LE=1 with D=1 gives 1QN=0; LE=0 with D=0 keeps 1QN=0; LE=1 gives 1QN=1.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, INPUT);
  digitalWrite(3, HIGH);
  digitalWrite(2, HIGH);        // transparent: 1QN = 0
  delay(5);
  Serial.print("LE=1 D=1 1QN="); Serial.println(digitalRead(4));
  digitalWrite(2, LOW);         // hold
  digitalWrite(3, LOW);         // D changes to 0, 1QN must not change
  delay(5);
  Serial.print("LE=0 D=0 1QN="); Serial.println(digitalRead(4));
  digitalWrite(2, HIGH);        // transparent: 1QN = 1
  delay(5);
  Serial.print("LE=1 D=0 1QN="); Serial.println(digitalRead(4));
}

void loop() {}
