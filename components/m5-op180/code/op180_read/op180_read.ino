// Print the limit switch output
// Reads the unit's digital output on D2 and prints HIGH or LOW.
// Wiring: Digital Output -> D2
const int SIG = 2;

void setup() {
  pinMode(SIG, INPUT);
  Serial.begin(9600);
}

void loop() {
  Serial.println(digitalRead(SIG) == HIGH ? "HIGH" : "LOW");
  delay(200);
}
