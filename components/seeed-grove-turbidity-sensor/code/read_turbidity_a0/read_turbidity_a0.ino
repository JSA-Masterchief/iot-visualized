// Read the Grove turbidity sensor analog output on A0 and print the volts.
// The wiki: the analog output goes down as the water gets cloudier. Calibrate with clear and cloudy water.
// Wiring: VCC -> 5V, GND -> GND, SIG -> A0. (The same yellow lead gives the digital output on D2, which this sketch does not use.)

const int TURB_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(TURB_PIN);
  float volts = raw * 5.0 / 1023.0;
  Serial.print("raw ");
  Serial.print(raw);
  Serial.print("  volts ");
  Serial.println(volts, 3);
  delay(500);
}
