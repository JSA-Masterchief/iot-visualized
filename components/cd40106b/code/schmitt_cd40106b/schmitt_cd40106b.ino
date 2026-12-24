// CD40106B Schmitt inverter: invert a signal from D2 and read the result on D3.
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
  digitalWrite(IN_PIN, HIGH);
  delay(500);
  Serial.print("A=1  G=");
  Serial.println(digitalRead(OUT_PIN));   // 0
  digitalWrite(IN_PIN, LOW);
  delay(500);
  Serial.print("A=0  G=");
  Serial.println(digitalRead(OUT_PIN));   // 1
}
