// 74HCT125: buffer 1 is enabled (1OE tied LOW). Buffers 2 to 4 are disabled (their OE tied HIGH), with their inputs tied LOW.
// Wiring: 1A (pin 2) -> D2, 1Y (pin 3) -> D3, 1OE (pin 1) -> GND, VCC -> 5V, GND -> GND.
// Expected: A=0 gives Y=0, A=1 gives Y=1 (non-inverting).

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
