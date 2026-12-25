// This zener is NOT wired to any Uno pin.
// Its breakdown voltage is above the 5 V limit of the Uno's analog inputs, so reading it from A0
// would damage the board. Use it with a supply above its voltage and measure it with a multimeter.
// This sketch only starts the serial port so the monitor stays quiet and the board stays safe.

void setup() {
  Serial.begin(9600);
  Serial.println("Zener not wired to the Uno. Measure it with a multimeter.");
}

void loop() {
  delay(5000);
}
