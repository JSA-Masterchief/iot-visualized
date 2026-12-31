// SparkFun ACS723 current sensor: turn the analog output into amps, no library.
// Wiring: VCC -> 5V, GND -> GND, VOUT -> A0. The sensed current goes through the IP+ and IP- pads, NOT through the Uno.
// At 5 V the output sits at half the supply (2.5 V) with no current and changes by 400 mV per amp (datasheet, 05AB part).
// The board's reading is ratiometric, so a different supply voltage shifts both numbers.

const int SENSE = A0;
const float VCC = 5.0;
const float SENS = 0.400;         // volts per amp

void setup() {
  Serial.begin(9600);
}

void loop() {
  float v = analogRead(SENSE) * VCC / 1023.0;
  float amps = (v - VCC / 2.0) / SENS;
  Serial.print(v, 3);
  Serial.print(" V   ");
  Serial.print(amps, 2);
  Serial.println(" A");
  delay(200);
}
