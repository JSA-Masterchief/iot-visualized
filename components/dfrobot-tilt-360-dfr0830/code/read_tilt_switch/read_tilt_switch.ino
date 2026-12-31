// Read the DFR0830 tilt switch on D2 and print the state. The wiki does not say which level means tilted,
// so check it on your board and change the comparison below if needed.
void setup() {
  pinMode(2, INPUT);
  Serial.begin(9600);
}

void loop() {
  Serial.println(digitalRead(2) == HIGH ? "high" : "low");
  delay(200);
}
