// PWM controller check: count the rising edges on D2 for one second and print the switching frequency.
// D2 must see the gate-drive OUTPUT pin through a resistive divider, because the output swings
// up to the chip's supply (about 13 V on a 15 V supply). Keep the signal under 5 V at D2.
// The expected frequency is 1.72 / (RT x CT) (datasheet); some parts halve it (see the part text).
volatile unsigned long edges = 0;

void countEdge() {
  edges++;
}

void setup() {
  Serial.begin(9600);
  attachInterrupt(digitalPinToInterrupt(2), countEdge, RISING);
}

void loop() {
  noInterrupts();
  unsigned long n = edges;
  edges = 0;
  interrupts();
  Serial.print("Switching frequency = ");
  Serial.print(n / 1000.0, 2);
  Serial.println(" kHz");
  delay(1000);
}
