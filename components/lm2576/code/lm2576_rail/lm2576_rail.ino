// Rail monitor: read a rail through a 2:1 divider on A0 (use it for rails above 5 V) and print the voltage.
// The divider is two equal resistors (for example 10 kOhm each) from the rail to GND, with the midpoint on A0.
const int RAIL_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  float volts = analogRead(RAIL_PIN) * 5.0 / 1023.0 * 2.0;
  Serial.print("rail = ");
  Serial.print(volts, 2);
  Serial.println(" V");
  delay(500);
}
