// 74LS191 binary up/down counter: the count rises on each clock edge while D/U is LOW
// Wiring: clock on D2; outputs read on D3, D4, D5, D6.
// Each pass pulses the clock once (HIGH then LOW) and prints the output levels.
const int CLK_PIN = 2;
const int DATA_PIN = -1;   // -1 when no data pin is used
const int N_OUT = 4;
const int OUT_PIN[N_OUT] = {3, 4, 5, 6};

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
