// Flex sensor in a divider on A0, mapped to a rough bend angle.
// Wiring: 5V -> flex -> A0 -> 47 kOhm -> GND. Calibrate FLAT and BENT for your sensor.

const int FLAT = 700, BENT = 420;

void setup() {
  Serial.begin(9600);
}

void loop() {
  int v = analogRead(A0);
  int angle = map(constrain(v, BENT, FLAT), FLAT, BENT, 0, 90);
  Serial.print(v); Serial.print("  -> about "); Serial.print(angle); Serial.println(" deg");
  delay(100);
}
