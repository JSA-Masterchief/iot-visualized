// TL494 check: count the pulses on D2 (from C1, through a pull-up to 5 V) for one second.
// In push-pull mode (OUTPUT CTRL tied to REF) each output runs at half the oscillator frequency.
volatile unsigned long pulses = 0;

void countPulse() {
  pulses++;
}

void setup() {
  Serial.begin(9600);
  pinMode(2, INPUT_PULLUP);
  attachInterrupt(digitalPinToInterrupt(2), countPulse, FALLING);
}

void loop() {
  noInterrupts();
  unsigned long n = pulses;
  pulses = 0;
  interrupts();
  Serial.print("Output pulses per second = ");
  Serial.println(n);
  delay(1000);
}
