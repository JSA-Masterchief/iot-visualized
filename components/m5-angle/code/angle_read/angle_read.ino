// Unit Angle: analog read
// Reads the unit's analog output and prints the raw value.
// On an Uno, analogRead() gives 0 to 1023 for 0 to 5 V.
// Wiring: AOUT -> A0
const int SIG = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  Serial.println(analogRead(SIG));
  delay(200);
}
