// 74LS595 serial-out: data on SER shifts through, read the serial output QH' (pin 9)
// Wiring: clock on D3 and data on D2; outputs read on D5.
// Each pass pulses the clock once (HIGH then LOW) and prints the output levels.
const int CLK_PIN = 3;
const int DATA_PIN = 2;   // -1 when no data pin is used
const int N_OUT = 1;
const int OUT_PIN[N_OUT] = {5};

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
