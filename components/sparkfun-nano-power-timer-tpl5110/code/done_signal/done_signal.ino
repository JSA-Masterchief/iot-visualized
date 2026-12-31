// SparkFun Nano Power Timer (TPL5110): tell the timer you are finished, no library.
// Wiring: DONE -> D4, GND -> GND. The Uno is powered from the board's VDD OUT pin and GND (not from USB at the same time).
// The timer switches the power on after the delay set by the DIP switch. When the work is done, a LOW to HIGH pulse on DONE
// switches the power off again until the next interval (guide).

int led = 13;
int donePin = 4;

void setup() {
  pinMode(led, OUTPUT);
  pinMode(donePin, OUTPUT);
  digitalWrite(donePin, LOW);
}

void loop() {
  digitalWrite(led, HIGH);        // do some work
  delay(1000);
  digitalWrite(led, LOW);
  delay(1000);
  digitalWrite(donePin, HIGH);    // work finished: ask the timer to cut the power
  delay(100);
  digitalWrite(donePin, LOW);
}
