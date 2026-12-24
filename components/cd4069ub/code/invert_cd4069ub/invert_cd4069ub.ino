// CD4069UB hex inverter: send a signal into gate A and read the inverted output on gate G.
// Wiring: A (pin 1) <- D2, G (pin 2) -> D3, B..F (pins 3, 5, 9, 11, 13) -> GND,
//         VDD (pin 14) -> 5V, VSS (pin 7) -> GND.

const int IN_PIN = 2;
const int OUT_PIN = 3;

void setup() {
  pinMode(IN_PIN, OUTPUT);
  pinMode(OUT_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int level = 0; level <= 1; level++) {
    digitalWrite(IN_PIN, level);
    delay(5);
    Serial.print("A=");
    Serial.print(level);
    Serial.print("  G=");
    Serial.println(digitalRead(OUT_PIN));   // always the opposite of A
    delay(800);
  }
}
