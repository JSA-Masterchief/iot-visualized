// Count the pulses from the flow sensor's NPN output on D2 and print the count once a second.
// The wiki gives the output as an NPN pulse signal but no pulses-per-litre figure, so this prints the raw count.
volatile unsigned long pulses = 0;

void countPulse() {
  pulses++;
}

void setup() {
  pinMode(2, INPUT);
  attachInterrupt(digitalPinToInterrupt(2), countPulse, FALLING);
  Serial.begin(9600);
}

void loop() {
  noInterrupts();
  unsigned long count = pulses;
  pulses = 0;
  interrupts();
  Serial.print("pulses in 1 s: ");
  Serial.println(count);
  delay(1000);
}
