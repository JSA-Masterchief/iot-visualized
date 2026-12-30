// Read the Grove GSR sensor on A0 and print the raw count (0 to 1023).
// The wiki: the input is skin resistance, not conductivity. Set the sensitivity with the on-board potentiometer.
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0 (NC not used).

const int GSR_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(GSR_PIN);
  Serial.print("GSR raw ");
  Serial.println(raw);
  delay(200);
}
