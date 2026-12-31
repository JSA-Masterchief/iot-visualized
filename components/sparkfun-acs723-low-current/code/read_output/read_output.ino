// SparkFun ACS723 Low Current sensor: read the amplified analog output, no library.
// Wiring: VCC -> 5V, GND -> GND, VO -> A0. The sensed current goes through the IP+ and IP- pads, NOT through the Uno.
// The on-board op amp has a Vref pot (zero level) and a gain pot (sensitivity). Set Vref with NO current flowing, then
// measure a known current and work out your volts per amp from the two readings.

const int SENSE = A0;

void setup() {
  Serial.begin(9600);
}

void loop() {
  float v = analogRead(SENSE) * 5.0 / 1023.0;
  Serial.print(v, 3);
  Serial.println(" V   (subtract your zero-current reading, divide by your volts per amp)");
  delay(300);
}
