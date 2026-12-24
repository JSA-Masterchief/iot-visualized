// CD4093B Schmitt NAND gate 1 (J = NOT(A AND B)).
// Wiring: A (pin 1) -> D2, B (pin 2) -> D3, J (pin 3) -> D4 (read), all other gate inputs -> GND,
//         VDD (pin 14) -> 5V, VSS (pin 7) -> GND.
// The sketch applies each A/B combination and prints the output. Expected: J is HIGH unless A and B are both HIGH (inputs switch with hysteresis).

const int A_PIN = 2;
const int B_PIN = 3;
const int OUT_PIN = 4;

void setup() {
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  pinMode(OUT_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int combo = 0; combo < 4; combo++) {
    int a = (combo >> 1) & 1;
    int b = combo & 1;
    digitalWrite(A_PIN, a);
    digitalWrite(B_PIN, b);
    delay(5);
    Serial.print("A=");
    Serial.print(a);
    Serial.print(" B=");
    Serial.print(b);
    Serial.print("  OUT=");
    Serial.println(digitalRead(OUT_PIN));
    delay(800);
  }
}
