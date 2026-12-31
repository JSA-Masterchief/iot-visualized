// Measure the frequency of the 555 PWM Output board on D2 (50% duty square wave).
// Wiring: VIN -> 5V, GND -> GND, SIG -> D2. Turn the Freq. Adjust trimmer and watch the number change.

const int PIN_SIG = 2;

void setup() {
  Serial.begin(9600);
  pinMode(PIN_SIG, INPUT);
}

void loop() {
  unsigned long hi = pulseIn(PIN_SIG, HIGH, 200000UL);
  unsigned long lo = pulseIn(PIN_SIG, LOW, 200000UL);
  if (hi && lo) {
    Serial.print("frequency about ");
    Serial.print(1000000.0 / (hi + lo));
    Serial.println(" Hz");
  } else {
    Serial.println("no signal (below about 5 Hz, or no power)");
  }
  delay(500);
}
