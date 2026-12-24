// CD4051B: read eight analog sensors through A0.
// Wiring: A -> D2, B -> D3, C -> D4, COM -> A0, INH, VEE, VSS -> GND, VDD -> 5V

const int SEL[3] = {2, 3, 4};

int readChannel(int ch) {
  for (int i = 0; i < 3; i++) digitalWrite(SEL[i], bitRead(ch, i));
  delayMicroseconds(50);                 // let the switch settle
  return analogRead(A0);
}

void setup() {
  for (int i = 0; i < 3; i++) pinMode(SEL[i], OUTPUT);
  Serial.begin(9600);
}

void loop() {
  for (int ch = 0; ch < 8; ch++) {
    Serial.print(readChannel(ch));
    Serial.print(ch < 7 ? '\t' : '\n');
  }
  delay(250);
}
