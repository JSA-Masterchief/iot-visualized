// Count pulses from the Grove chest strap heart rate sensor on D2 with an interrupt.
// The wiki: connect to digital port D2; the example uses attachInterrupt(0, ..., RISING) on digital port 2.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D2 (NC not used).
const int CS_PIN = 2;
volatile unsigned long beats = 0;

void onBeat() {
  beats++;
}

void setup() {
  Serial.begin(9600);
  pinMode(CS_PIN, INPUT);
  attachInterrupt(0, onBeat, RISING);
}

void loop() {
  delay(10000);
  noInterrupts();
  unsigned long n = beats;
  beats = 0;
  interrupts();
  Serial.print("pulses in 10 s: ");
  Serial.println(n);
}
