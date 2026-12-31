// Count the pulses coming out of the TSSP77038 38KHz IR demodulator.
// The output is the demodulated signal, with no remote-control filtering, so expect extra pulses.
// Wiring: VIN -> 5V, GND -> GND, SIG -> D2.

const int PIN_SIG = 2;
volatile unsigned long edges = 0;

void onEdge() { edges++; }

void setup() {
  Serial.begin(9600);
  pinMode(PIN_SIG, INPUT);
  attachInterrupt(digitalPinToInterrupt(PIN_SIG), onEdge, CHANGE);
}

void loop() {
  noInterrupts();
  unsigned long n = edges;
  edges = 0;
  interrupts();
  Serial.print("edges in the last second: ");
  Serial.println(n);
  delay(1000);
}
