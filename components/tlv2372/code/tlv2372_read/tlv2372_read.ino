// TLV2372 output check: read amplifier 1's output on A0 and print the voltage.
// Wire it as a buffer (1OUT to 1IN-) with the input on 1IN+ to test it.
const int OUT1_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  float volts = analogRead(OUT1_PIN) * 5.0 / 1023.0;
  Serial.print("1OUT = ");
  Serial.print(volts, 3);
  Serial.println(" V");
  delay(500);
}
