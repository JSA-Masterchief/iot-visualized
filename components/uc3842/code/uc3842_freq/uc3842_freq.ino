// PWM controller check: count the rising edges on D2 (the OUTPUT pin, through a divider so it stays under 5 V)
// for one second. The switching frequency is about 1.72 / (RT x CT) (datasheet), so compare the printed number.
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
