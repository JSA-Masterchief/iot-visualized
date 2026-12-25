// @TITLE@
// Walk one output on at a time through all 8 drain outputs (chase).
// Wiring: SERIN -> D11, SRCK -> D13, RCK -> D10, G tied to GND (outputs enabled), SRCLR tied to 5V (no clear),
// VCC -> 5V, all PGND and LGND pins -> GND. Each DRAIN pin sinks current from a load on its own supply (up to 50 V).

const int SERIN = 11;
const int SRCK = 13;
const int RCK = 10;

void setup() {
  pinMode(SERIN, OUTPUT);
  pinMode(SRCK, OUTPUT);
  pinMode(RCK, OUTPUT);
}

void loop() {
  for (int b = 0; b < 8; b++) {
    digitalWrite(RCK, LOW);
    shiftOut(SERIN, SRCK, MSBFIRST, 1 << b);
    digitalWrite(RCK, HIGH);           // copy the shift register to the outputs
    delay(200);
  }
}
