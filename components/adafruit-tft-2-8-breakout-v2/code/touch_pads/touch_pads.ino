// Read the four resistive touch pads of the 2.8 TFT breakout v2 on the analog pins A0 to A3.
// Wiring: X+ -> A0, Y+ -> A1, X- -> A2, Y- -> A3.
// The guide says the pads can be read with analog pins. This sketch only reads the pads as they are;
// it does not drive them. Measuring a touch point needs the pads driven in turn, which is a separate step.

void setup() {
  Serial.begin(9600);
}

void loop() {
  Serial.print("X+ "); Serial.print(analogRead(A0));
  Serial.print("  Y+ "); Serial.print(analogRead(A1));
  Serial.print("  X- "); Serial.print(analogRead(A2));
  Serial.print("  Y- "); Serial.println(analogRead(A3));
  delay(200);
}
