// Count the pulses from the Grove ear-clip heart rate sensor on D2 and print beats per minute every 10 seconds.
// The wiki: connect to digital port D2; about a minute to get a valid heart rate.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used).
// The count assumes one rising edge per heartbeat; check it against a reference before you trust it.
const int HR_PIN = 2;
volatile unsigned long pulses = 0;

void onPulse() {
  pulses++;
}

void setup() {
  Serial.begin(9600);
  pinMode(HR_PIN, INPUT);
  attachInterrupt(digitalPinToInterrupt(HR_PIN), onPulse, RISING);
}

void loop() {
  delay(10000);
  noInterrupts();
  unsigned long n = pulses;
  pulses = 0;
  interrupts();
  Serial.print("beats per minute ~ ");
  Serial.println(n * 6);
}
