// Unit Key: key check
// Reads the unit's digital signal and prints HIGH or LOW.
// Wiring: KEY_OUT -> D2
const int SIG = 2;

void setup() {
  pinMode(SIG, INPUT);
  Serial.begin(9600);
}

void loop() {
  Serial.println(digitalRead(SIG) == HIGH ? "HIGH" : "LOW");
  delay(200);
}
