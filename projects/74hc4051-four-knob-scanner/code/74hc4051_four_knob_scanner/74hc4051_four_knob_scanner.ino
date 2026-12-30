// Four knobs, one analog pin: a 74HC4051 connects each pot's wiper to A0 in turn.
// Wiring: 74HC4051 S0 -> D2, S1 -> D3, S2 -> D4, COM -> A0, EN -> GND_1, VEE -> GND_1, GND -> GND_2, VCC -> 5V
//         each pot: CCW -> GND_1, CW -> 5V, WIPER -> CH0, CH1, CH2, CH3
// Libraries: none

const int SELECT_PINS[3] = {2, 3, 4};   // S0 (lowest bit), S1, S2

void selectChannel(int ch) {
  for (int bit = 0; bit < 3; bit++) {
    digitalWrite(SELECT_PINS[bit], (ch >> bit) & 1);
  }
  delayMicroseconds(10);                // let the switch settle
}

void setup() {
  Serial.begin(9600);
  for (int bit = 0; bit < 3; bit++) {
    pinMode(SELECT_PINS[bit], OUTPUT);
  }
}

void loop() {
  int values[4];
  for (int ch = 0; ch < 4; ch++) {
    selectChannel(ch);
    values[ch] = analogRead(A0);        // 0 to 1023
  }

  for (int ch = 0; ch < 4; ch++) {
    Serial.print("k");
    Serial.print(ch);
    Serial.print("=");
    Serial.print(values[ch]);
    Serial.print("  ");
  }
  Serial.println();
  delay(500);
}
