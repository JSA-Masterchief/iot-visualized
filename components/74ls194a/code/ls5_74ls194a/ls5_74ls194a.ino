// 74LS194A shift right: serial data on SR SER moves across QA to QD (S0 HIGH, S1 LOW)
// Wiring: clock on D5 and data on D2; outputs read on D6, D7, D8, D9.
// Each pass pulses the clock once (HIGH then LOW) and prints the output levels.
const int CLK_PIN = 5;
const int DATA_PIN = 2;   // -1 when no data pin is used
const int N_OUT = 4;
const int OUT_PIN[N_OUT] = {6, 7, 8, 9};

void setup() {
  Serial.begin(9600);
  pinMode(CLK_PIN, OUTPUT);
  digitalWrite(CLK_PIN, LOW);
  if (DATA_PIN >= 0) pinMode(DATA_PIN, OUTPUT);
  for (int j = 0; j < N_OUT; j++) pinMode(OUT_PIN[j], INPUT);
}

void loop() {
  for (int k = 0; k < 16; k++) {
    if (DATA_PIN >= 0) digitalWrite(DATA_PIN, k & 1);
    digitalWrite(CLK_PIN, HIGH);
    delay(5);
    digitalWrite(CLK_PIN, LOW);
    delay(5);
    for (int j = 0; j < N_OUT; j++) Serial.print(digitalRead(OUT_PIN[j]));
    Serial.println();
  }
  Serial.println();
  delay(2000);
}
