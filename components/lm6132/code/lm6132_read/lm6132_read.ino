// LM6132 output check: read amplifier A's output on A0 and print the voltage.
// Wire it as a buffer (OUT A to -IN A) with the input signal on +IN A to test it.
const int OUT_A_PIN = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  float volts = analogRead(OUT_A_PIN) * 5.0 / 1023.0;
  Serial.print("OUT A = ");
  Serial.print(volts, 3);
  Serial.println(" V");
  delay(500);
}
