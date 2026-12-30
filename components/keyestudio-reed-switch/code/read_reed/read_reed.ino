// Read the reed switch module on D2 and print its signal level.
// The wiki gives the pin names (-, +, S) and the supply, but not the polarity of the signal,
// so the sketch prints the level and leaves the magnet polarity to you to check.
const int REED_PIN = 2;

void setup() {
  pinMode(REED_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  Serial.println(digitalRead(REED_PIN) == HIGH ? "signal HIGH" : "signal LOW");
  delay(300);
}
