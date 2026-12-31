// Read the SEN-IR01 infrared distance sensor on A0 (Joy-IT example, same conversion formula).
float getDistance() {
  int value = analogRead(A0);
  float voltage = map(value, 0, 1024, 0, 5000) / 1000.0;
  return 28.153 * pow(voltage, -1.175);
}

void setup() {
  Serial.begin(9600);
}

void loop() {
  Serial.print("Distance: ");
  Serial.print(getDistance());
  Serial.println(" cm");
  delay(1000);
}
