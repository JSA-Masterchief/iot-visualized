// Check a logic gate's truth table: drive its inputs from pins 2 and 3, read its output on pin 4.
// Wiring: 1A -> D2, 1B -> D3, 1Y -> D4, VCC -> 5V, GND -> GND (tie all unused inputs to GND)

void setup() {
  pinMode(2, OUTPUT); pinMode(3, OUTPUT); pinMode(4, INPUT);
  Serial.begin(9600);
  for (int a = 0; a < 2; a++)
    for (int b = 0; b < 2; b++) {
      digitalWrite(2, a); digitalWrite(3, b); delay(5);
      Serial.print(a); Serial.print(' '); Serial.print(b);
      Serial.print(" -> "); Serial.println(digitalRead(4));
    }
}

void loop() {}
