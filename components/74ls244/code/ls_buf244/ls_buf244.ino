// 74LS244: one buffer from the octal group. Input 1A1 is driven from D2 and output 1Y1 is read on D3.
// The enable 1G (pin 1) and 2G (pin 19) are tied to GND so the outputs are on.
// Wiring: 1A1 -> D2, 1Y1 -> D3, 1G and 2G -> GND, VCC -> 5V, GND -> GND, the other inputs -> GND.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, INPUT);
}

void loop() {
  for (int a = 0; a <= 1; a++) {
    digitalWrite(2, a);
    delay(5);
    Serial.print("1A1 = "); Serial.print(a);
    Serial.print("  ->  1Y1 = "); Serial.println(digitalRead(3));
  }
  delay(1000);
}
