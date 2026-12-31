// Read the SEN-UV01 (GUVA-S12SD) analog UV sensor on A0, as in Joy-IT's Arduino example.
void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A0);
  float volts = raw / 1024.0 * 5.0;
  Serial.print("sensor reading = ");
  Serial.print(raw);
  Serial.print(", sensor voltage = ");
  Serial.print(volts, 3);
  Serial.println(" V");
  delay(1000);
}
