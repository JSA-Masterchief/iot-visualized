// Read the Grove mouse encoder: channel A on D3 (interrupt pin), channel B on D4.
// The wiki's example uses encoder0PinA = 3 and encoder0PinB = 4 with +5V.
// On a rising edge of A, B tells the direction. The wiki does not map the yellow and white leads to A and B.
// Wiring: VCC -> 5V, GND -> GND, A -> D3, B -> D4.
const int PIN_A = 3;
const int PIN_B = 4;
volatile long position = 0;

void onA() {
  if (digitalRead(PIN_B) == HIGH) {
    position++;
  } else {
    position--;
  }
}

void setup() {
  Serial.begin(9600);
  pinMode(PIN_A, INPUT);
  pinMode(PIN_B, INPUT);
  attachInterrupt(digitalPinToInterrupt(PIN_A), onA, RISING);
}

void loop() {
  noInterrupts();
  long p = position;
  interrupts();
  Serial.println(p);
  delay(200);
}
