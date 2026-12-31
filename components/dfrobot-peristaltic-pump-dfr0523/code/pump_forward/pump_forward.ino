// Drive the DFR0523 pump controller on D9 with the PPM pulse train from the wiki.
// A 1000 us high pulse inside the 500-1400 us forward band runs the pump forward.
// A 2 ms period gives the 500 Hz PPM rate in the wiki specification table.
const int PUMP_PIN = 9;

void setup() {
  pinMode(PUMP_PIN, OUTPUT);
}

void loop() {
  digitalWrite(PUMP_PIN, HIGH);
  delayMicroseconds(1000);
  digitalWrite(PUMP_PIN, LOW);
  delayMicroseconds(1000);
}
