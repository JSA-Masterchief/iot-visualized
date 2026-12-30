// Drive channel 1 of a ULN2004A from Uno pin D2.
// Output 1C (pin 16) pulls the load to ground: put the load between its supply and pin 16.
const int CH1_IN = 2;

void setup() {
  pinMode(CH1_IN, OUTPUT);
  digitalWrite(CH1_IN, LOW);
}

void loop() {
  digitalWrite(CH1_IN, HIGH);   // channel on: output 1C pulls its load low
  delay(1000);
  digitalWrite(CH1_IN, LOW);    // channel off
  delay(1000);
}
