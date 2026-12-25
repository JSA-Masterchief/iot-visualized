// 74HCT4051: S0, S1, S2 pick the channel; E is LOW (enabled); VEE is GND. Channel 0 is driven HIGH by D9 and channel 1 LOW by D10.
// Wiring: S0 (pin 11) -> D2, S1 (pin 10) -> D3, S2 (pin 9) -> D4, COM (pin 3) -> A0, CH0 (pin 13) -> D9, CH1 (pin 14) -> D10,
// E (pin 6) -> GND, VEE (pin 7) -> GND, VCC -> 5V, GND -> GND. Channels 2 to 7 are left open.
// Expected: channel 0 reads near 1023 (D9 is HIGH). Channel 1 reads near 0 (D10 is LOW).

void setup() {
  Serial.begin(9600);
  pinMode(2, OUTPUT);
  pinMode(3, OUTPUT);
  pinMode(4, OUTPUT);
  pinMode(9, OUTPUT);
  pinMode(10, OUTPUT);
  digitalWrite(9, HIGH);
  digitalWrite(10, LOW);
  for (int ch = 0; ch < 2; ch++) {
    digitalWrite(2, ch & 1);
    digitalWrite(3, (ch >> 1) & 1);
    digitalWrite(4, (ch >> 2) & 1);
    delay(5);
    Serial.print("channel "); Serial.print(ch);
    Serial.print(" reads "); Serial.println(analogRead(A0));
  }
}

void loop() {}
