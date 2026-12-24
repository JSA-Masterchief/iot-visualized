// 74HC390 counter 1, clock A: send a falling edge on D2 and read QA on D3.
// Wiring: 1CLKA (pin 1) <- D2, 1QA (pin 3) -> D3, 1CLR (pin 2) -> GND, 1CLKB (pin 4) -> 5V (unused),
//         2CLKA (15), 2CLKB (12) -> 5V, 2CLR (14) -> GND, VCC (16) -> 5V, GND (8) -> GND.

const int CLK = 2;
const int QA = 3;

void setup() {
  pinMode(CLK, OUTPUT);
  pinMode(QA, INPUT);
  digitalWrite(CLK, HIGH);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(CLK, LOW);               // falling edge counts
  delay(5);
  digitalWrite(CLK, HIGH);
  delay(5);
  Serial.print("1QA = ");
  Serial.println(digitalRead(QA));
  delay(500);
}
