// Print the laser receiver output
// Reads the unit's digital output on D2 and prints HIGH or LOW.
// Wiring: DOUT -> D2
const int SIG = 2;

void setup() {
  pinMode(SIG, INPUT);
  Serial.begin(9600);
}

void loop() {
  Serial.println(digitalRead(SIG) == HIGH ? "HIGH" : "LOW");
  delay(200);
}
