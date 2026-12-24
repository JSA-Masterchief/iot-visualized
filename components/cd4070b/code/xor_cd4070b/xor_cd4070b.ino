// CD4070B gate J (A = pin 1, B = pin 2, output J = pin 3): show the XOR truth table on the serial monitor.
// Wiring: A (1) <- D2, B (2) <- D3, J (3) -> D4 (read), VDD (14) -> 5V, VSS (7) -> GND.
// Unused inputs C, D, E, F, G, H are tied to GND (pins 5, 6, 8, 9, 12, 13) so they do not float.

void setup() {
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int n = 0; n < 4; n++) {
    int a = (n >> 1) & 1;
    int b = n & 1;
    digitalWrite(2, a);
    digitalWrite(3, b);
    delay(10);
    Serial.print("A=");
    Serial.print(a);
    Serial.print(" B=");
    Serial.print(b);
    Serial.print(" -> J=");
    Serial.println(digitalRead(4));
    delay(700);
  }
  delay(1000);
}
