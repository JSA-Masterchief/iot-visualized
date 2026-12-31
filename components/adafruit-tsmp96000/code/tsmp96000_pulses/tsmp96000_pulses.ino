// Print the length of each low pulse from the TSMP96000 receiver (a remote's button press shows as a burst).
// Wiring: V+ -> 5V, GND -> GND, SIG -> D2. The board outputs the demodulated signal for 20 to 60KHz carriers.

const int PIN_SIG = 2;

void setup() {
  Serial.begin(115200);
  pinMode(PIN_SIG, INPUT);
}

void loop() {
  unsigned long low = pulseIn(PIN_SIG, LOW, 100000UL);
  if (low) {
    Serial.print("pulse low for ");
    Serial.print(low);
    Serial.println(" us");
  }
}
