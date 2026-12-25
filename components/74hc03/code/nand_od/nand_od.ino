// 74HC03: gate 1 is an open-drain NAND. The output can only pull LOW, so the Uno's internal pull-up
// on D4 supplies the HIGH level. Y reads LOW only when A and B are both HIGH.
// Wiring: 1A (pin 1) -> D2, 1B (pin 2) -> D3, 1Y (pin 3) -> D4, VCC -> 5V, GND -> GND.
// Unused gate inputs are tied LOW.
// Expected: A=0 B=0 Y=1, A=0 B=1 Y=1, A=1 B=0 Y=1, A=1 B=1 Y=0.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, INPUT_PULLUP);
  for (int v = 0; v < 4; v++) {
    int a = (v >> 1) & 1;
    int b = v & 1;
    digitalWrite(2, a);
    digitalWrite(3, b);
    delay(5);
    Serial.print("A="); Serial.print(a);
    Serial.print(" B="); Serial.print(b);
    Serial.print("  Y="); Serial.println(digitalRead(4));
  }
}

void loop() {}
