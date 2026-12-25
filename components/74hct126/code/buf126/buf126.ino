// 74HCT126: buffer 1 is enabled by D5 (OE1 HIGH). Buffers 2 to 4 are disabled (OE tied LOW), with inputs tied LOW.
// Wiring: 1OE (pin 1) -> D5, 1A (pin 2) -> D2, 1Y (pin 3) -> D3, VCC -> 5V, GND -> GND.
// Expected: with the enable HIGH, A=0 gives Y=0 and A=1 gives Y=1. With the enable LOW, Y is high impedance.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, INPUT);
  pinMode(5, OUTPUT);
  for (int en = 0; en < 2; en++) {
    digitalWrite(5, en);
    digitalWrite(2, HIGH);
    delay(5);
    Serial.print("OE="); Serial.print(en);
    Serial.print("  A=1  Y="); Serial.println(digitalRead(3));
  }
}

void loop() {}
