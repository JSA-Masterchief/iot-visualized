// Count pulses from the SEN0217 flow sensor on D2 and print litres per minute once a second.
// The wiki says 1 litre is 450 square waves (pulses).
const int FLOW_PIN = 2;
volatile unsigned long pulses = 0;

void countPulse() {
  pulses++;
}

void setup() {
  pinMode(FLOW_PIN, INPUT);
  attachInterrupt(digitalPinToInterrupt(FLOW_PIN), countPulse, RISING);
  Serial.begin(9600);
}

void loop() {
  noInterrupts();
  unsigned long count = pulses;
  pulses = 0;
  interrupts();
  // pulses in the last second -> pulses per minute -> litres per minute
  float litresPerMinute = (count * 60.0) / 450.0;
  Serial.print("L/min: ");
  Serial.println(litresPerMinute, 2);
  delay(1000);
}
