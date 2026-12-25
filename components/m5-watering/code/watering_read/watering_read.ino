// Read the soil moisture level
// Reads the unit's analog output on A0 and prints the raw value.
// On an Uno, analogRead() gives 0 to 1023 for 0 to 5 V.
// Wiring: Analog Output -> A0
const int SIG = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  Serial.println(analogRead(SIG));
  delay(200);
}
