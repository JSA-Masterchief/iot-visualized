// SparkFun USB-C breakout: this board only breaks out the USB-C connector pins, so there is no logic to run.
// It carries VBUS, GND, CC1, CC2, D+ and D- to a 0.1 inch header (product page). This sketch only blinks the Uno's own LED
// so the project still builds.

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
}

void loop() {
  digitalWrite(LED_BUILTIN, HIGH);
  delay(500);
  digitalWrite(LED_BUILTIN, LOW);
  delay(500);
}
