// Pulse the gate of a thyristor (SCR) on pin D7: a 10 ms pulse every 3 seconds.
// Wiring: gate through 1 kOhm to D7; cathode to GND; anode to the load's + side.
// Once it fires, it stays on until the anode current drops to almost zero. The gate pulse cannot turn it off.

const int GATE = 7;

void setup() {
  pinMode(GATE, OUTPUT);
  digitalWrite(GATE, LOW);
}

void loop() {
  digitalWrite(GATE, HIGH);
  delay(10);
  digitalWrite(GATE, LOW);
  delay(3000);
}
