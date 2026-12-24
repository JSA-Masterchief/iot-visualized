// Hold the triac's trigger line on (through an opto-isolator, pin 7) for the mains.
// The triac switches on at the next mains zero crossing and stays on until the current stops.
// Never connect this to mains until the isolation and enclosure are checked.

const int GATE_DRIVE = 7;

void setup() {
  pinMode(GATE_DRIVE, OUTPUT);
  digitalWrite(GATE_DRIVE, LOW);
}

void loop() {
  digitalWrite(GATE_DRIVE, HIGH); delay(2000);
  digitalWrite(GATE_DRIVE, LOW);  delay(2000);
}
