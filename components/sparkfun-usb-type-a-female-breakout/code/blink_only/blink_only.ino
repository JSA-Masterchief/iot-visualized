// SparkFun USB Type A female breakout: this board only breaks a connector out to a 0.1 inch header, so there is no logic to run.
// This sketch only blinks the Uno's own LED so the project still builds.

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
}

void loop() {
  digitalWrite(LED_BUILTIN, HIGH);
  delay(500);
  digitalWrite(LED_BUILTIN, LOW);
  delay(500);
}
