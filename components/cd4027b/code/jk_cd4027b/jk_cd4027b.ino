// CD4027B JK flip-flop 1 used as a set/reset bit.
// Wiring: J1 (pin 10) -> D2, K1 (pin 11) -> D3, CLOCK1 (pin 13) -> D4, Q1 (pin 15) -> D5 (read),
//         SET1 (pin 9) and RESET1 (pin 12) -> GND, channel 2 inputs (pins 3, 4, 5, 6, 7) -> GND,
//         VDD (pin 16) -> 5V, VSS (pin 8) -> GND.
// Rule from the datasheet table: J=1,K=0 sets Q on the rising edge; J=0,K=1 resets Q; J=K=0 holds Q.

const int J_PIN = 2;
const int K_PIN = 3;
const int CLK_PIN = 4;
const int Q_PIN = 5;

void clockOnce() {
  digitalWrite(CLK_PIN, LOW);
  delayMicroseconds(10);
  digitalWrite(CLK_PIN, HIGH);           // positive-going edge takes J/K
  delayMicroseconds(10);
  digitalWrite(CLK_PIN, LOW);
}

void setup() {
  pinMode(J_PIN, OUTPUT);
  pinMode(K_PIN, OUTPUT);
  pinMode(CLK_PIN, OUTPUT);
  pinMode(Q_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(J_PIN, HIGH); digitalWrite(K_PIN, LOW);   // set
  clockOnce();
  Serial.print("after J=1,K=0 clock: Q=");
  Serial.println(digitalRead(Q_PIN));                     // expect 1
  delay(500);

  digitalWrite(J_PIN, LOW); digitalWrite(K_PIN, HIGH);   // reset
  clockOnce();
  Serial.print("after J=0,K=1 clock: Q=");
  Serial.println(digitalRead(Q_PIN));                     // expect 0
  delay(500);
}
