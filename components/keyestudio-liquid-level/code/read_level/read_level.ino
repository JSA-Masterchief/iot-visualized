// Read the non-contact liquid level sensor on D2.
// The wiki gives the output levels (high 3.3 V to 9 V, low 0 V) but not which level means "liquid present",
// so the sketch prints the level and you check it against a known full and empty container.
const int LEVEL_PIN = 2;

void setup() {
  pinMode(LEVEL_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  Serial.println(digitalRead(LEVEL_PIN) == HIGH ? "signal HIGH" : "signal LOW");
  delay(500);
}
