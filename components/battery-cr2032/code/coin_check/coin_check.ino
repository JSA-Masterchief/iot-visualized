// Check a CR2032 under a light load.
// Wiring: cell + -> A0 and -> 10 kOhm -> GND (a small test load); cell - -> GND

void setup() {
  Serial.begin(9600);
}

void loop() {
  float v = analogRead(A0) * 5.0 / 1023.0;
  Serial.print(v, 2);
  Serial.println(v > 2.8 ? " V  good" : v > 2.5 ? " V  getting low" : " V  replace it");
  delay(2000);
}
