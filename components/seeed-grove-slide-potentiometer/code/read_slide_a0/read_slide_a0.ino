// Read the Grove slide potentiometer on A0 and print the position and voltage.
// The wiki: the output runs from 0 V at GND to Vcc at the far end, so the reading tracks the supply.
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0 (NC not used).

const int SLIDE_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(SLIDE_PIN);
  float volts = raw * 5.0 / 1023.0;
  Serial.print("raw ");
  Serial.print(raw);
  Serial.print("  volts ");
  Serial.println(volts, 3);
  delay(200);
}
