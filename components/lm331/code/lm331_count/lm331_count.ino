// LM331 voltage-to-frequency converter: count the FOUT pulses on D2 for one second and print the rate.
// FOUT (pin 3) is open collector. The Uno's internal pull-up is used here; a 10 kOhm pull-up to 5 V works too.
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
  Serial.print("FOUT = ");
  Serial.print(n);
  Serial.println(" Hz");
  delay(1000);
}
