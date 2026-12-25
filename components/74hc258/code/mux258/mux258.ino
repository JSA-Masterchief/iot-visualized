// 74HC258: channel 1, inverting. Select LOW passes NOT 1A, select HIGH passes NOT 1B.
// Wiring: A/B (pin 1) -> D2, 1A (pin 2) -> D3, 1B (pin 3) -> D4, 1Y (pin 4) -> D5, G (pin 15) -> GND (enabled),
// 2A to 4B tied LOW, VCC -> 5V, GND -> GND.
// Expected with 1A = 1 and 1B = 0: select 0 gives 1Y = 0; select 1 gives 1Y = 1.

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, OUTPUT);
  pinMode(5, INPUT);
  digitalWrite(3, HIGH);    // 1A = 1
  digitalWrite(4, LOW);     // 1B = 0
}

void loop() {
  for (int sel = 0; sel < 2; sel++) {
    digitalWrite(2, sel);
    delay(5);
    Serial.print("select "); Serial.print(sel);
    Serial.print(" -> 1Y = "); Serial.println(digitalRead(5));
  }
  delay(2000);
}
