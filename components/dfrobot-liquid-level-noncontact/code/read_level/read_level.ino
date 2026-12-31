// Read the SEN0204 non-contact liquid level sensor (Y25-T12V) on D2 and print its level.
// The wiki gives OUT as high at the supply level and low at 0 V; which level means "liquid" is not stated.
const int LEVEL_PIN = 2;

void setup() {
  pinMode(LEVEL_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  Serial.println(digitalRead(LEVEL_PIN) == HIGH ? "OUT HIGH" : "OUT LOW");
  delay(500);
}
