// CD4013B dual D flip-flop, channel 1 only.
// Wiring: CLOCK1 (pin 3) -> D2, D1 (pin 5) -> D3, Q1 (pin 1) -> D4 (input),
//         RESET1 (pin 4), SET1 (pin 6), CLOCK2 (pin 11), D2 (pin 9), RESET2 (pin 10), SET2 (pin 8) -> GND,
//         VDD (pin 14) -> 5V, VSS (pin 7) -> GND.
// Each loop: put a bit on D, pulse the clock, then read Q. Q takes the value of D on the clock edge.

const int CLK = 2;
const int DATA = 3;
const int Q = 4;

void clockBit(int bit) {
  digitalWrite(DATA, bit);
  delayMicroseconds(10);
  digitalWrite(CLK, HIGH);      // rising edge: Q copies D
  delayMicroseconds(10);
  digitalWrite(CLK, LOW);
  delayMicroseconds(10);
  Serial.print("D=");
  Serial.print(bit);
  Serial.print("  Q=");
  Serial.println(digitalRead(Q));
}

void setup() {
  pinMode(CLK, OUTPUT);
  pinMode(DATA, OUTPUT);
  pinMode(Q, INPUT);
  digitalWrite(CLK, LOW);
  Serial.begin(9600);
}

void loop() {
  clockBit(1);
  delay(500);
  clockBit(0);
  delay(500);
}
