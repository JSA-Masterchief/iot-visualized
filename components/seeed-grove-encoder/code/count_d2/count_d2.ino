// Count pulses from the Grove rotary encoder. D2 (yellow lead) raises an interrupt on every change.
// The wiki gives no direction convention, so this sketch prints the count and the state of D3 (white lead).
// Wiring: VCC -> 5V, GND -> GND, D2 -> yellow, D3 -> white.

const int PULSE_PIN = 2;   // interrupt 0 on the Uno
const int OTHER_PIN = 3;

volatile long pulses = 0;

void onPulse() {
  pulses++;
}

void setup() {
  pinMode(PULSE_PIN, INPUT);
  pinMode(OTHER_PIN, INPUT);
  attachInterrupt(digitalPinToInterrupt(PULSE_PIN), onPulse, CHANGE);
  Serial.begin(9600);
}

void loop() {
  noInterrupts();
  long count = pulses;
  interrupts();
  Serial.print("pulses ");
  Serial.print(count);
  Serial.print("  D3 is ");
  Serial.println(digitalRead(OTHER_PIN) == HIGH ? "HIGH" : "LOW");
  delay(250);
}
