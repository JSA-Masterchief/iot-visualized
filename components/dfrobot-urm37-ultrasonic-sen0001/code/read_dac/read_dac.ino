// Read the URM37 DAC_OUT voltage on A0 and print the raw count.
// The wiki says the voltage is proportional to distance but gives no scale, so only counts are printed.
void setup() {
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(A0);
  Serial.print("dac counts: ");
  Serial.println(raw);
  delay(200);
}
