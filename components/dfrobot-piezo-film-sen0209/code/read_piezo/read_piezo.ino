// Read the SEN0209 piezo film vibration sensor on A0 and print the raw count.
// The wiki gives no output level or threshold, so the sketch prints the raw value only.
void setup() {
  Serial.begin(9600);
}

void loop() {
  Serial.println(analogRead(A0));
  delay(50);
}
