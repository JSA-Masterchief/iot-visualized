// Read the FS-IR02 output on D2. The wiki gives a low below 0.1 V and a high above 4.6 V, so it is a digital level.
// The wiki's page does not say which level means liquid, so the sketch prints the level as it is.
const int LEVEL_PIN = 2;

void setup() {
  pinMode(LEVEL_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  Serial.println(digitalRead(LEVEL_PIN) == HIGH ? "output high" : "output low");
  delay(500);
}
