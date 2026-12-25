// Timer check: count the rising edges on D2 for one second and print the output frequency.
// Wire the timer OUT pin to D2 through a 1 kOhm resistor. The timer needs its own supply and timing parts
// (see the part text); the Uno only reads the output.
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
  Serial.print("Output frequency = ");
  Serial.print(n);
  Serial.println(" Hz");
  delay(1000);
}
