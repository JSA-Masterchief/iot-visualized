// 74LS377 octal register: D on 1D is stored on each rising clock edge while G is LOW
// Wiring: clock on D2 and data on D3; outputs read on D4.
// Each pass pulses the clock once (HIGH then LOW) and prints the output levels.
const int CLK_PIN = 2;
const int DATA_PIN = 3;   // -1 when no data pin is used
const int N_OUT = 1;
const int OUT_PIN[N_OUT] = {4};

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
