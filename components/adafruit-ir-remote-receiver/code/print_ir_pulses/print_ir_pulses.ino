// Print the length of each demodulated pulse from the IR remote receiver (a remote's button press shows as a burst).
// Wiring: V+ -> 5V, GND -> GND, Sig -> D2. A decoder library such as IRremote turns these pulses into button codes.

const int PIN_SIG = 2;

void setup() {
  Serial.begin(115200);
  pinMode(PIN_SIG, INPUT);
}

void loop() {
  unsigned long low = pulseIn(PIN_SIG, LOW, 100000UL);   // the receiver idles high and pulls low while a carrier is received
  if (low) {
    Serial.print("pulse low for ");
    Serial.print(low);
    Serial.println(" us");
  }
}
