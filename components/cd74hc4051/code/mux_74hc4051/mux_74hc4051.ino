// 74HC4051 8-to-1 analog multiplexer: read channel 0 and channel 1 through the COM pin.
// Wiring: S0 (pin 11) -> D2, S1 (pin 10) -> D3, S2 (pin 9) -> D4, E (pin 6) -> GND,
//         COM (pin 3) -> A0, CH A0 (pin 13) -> D6 (driven HIGH by the sketch),
//         CH A1 (pin 14) -> D7 (driven LOW by the sketch),
//         VCC (pin 16) -> 5V, VEE (pin 7) -> GND, GND (pin 8) -> GND.

const int S0 = 2, S1 = 3, S2 = 4;
const int SRC_HIGH = 6;   // feeds channel 0
const int SRC_LOW = 7;    // feeds channel 1

void selectChannel(int ch) {
  digitalWrite(S0, ch & 1);
  digitalWrite(S1, (ch >> 1) & 1);
  digitalWrite(S2, (ch >> 2) & 1);
}

void setup() {
  pinMode(S0, OUTPUT);
  pinMode(S1, OUTPUT);
  pinMode(S2, OUTPUT);
  pinMode(SRC_HIGH, OUTPUT);
  pinMode(SRC_LOW, OUTPUT);
  digitalWrite(SRC_HIGH, HIGH);
  digitalWrite(SRC_LOW, LOW);
  Serial.begin(9600);
}

void loop() {
  for (int ch = 0; ch < 2; ch++) {
    selectChannel(ch);
    delay(5);                              // let the switch settle
    int raw = analogRead(A0);
    Serial.print("channel ");
    Serial.print(ch);
    Serial.print(" = ");
    Serial.print(raw * 5.0 / 1023.0, 2);
    Serial.println(" V");
    delay(800);
  }
}
