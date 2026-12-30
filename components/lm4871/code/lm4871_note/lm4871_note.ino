// LM4871 1.5 W audio amplifier: this model is not wired to the Uno.
// The audio input and the speaker need a signal source and a bridged speaker load.
// Read the datasheet's shutdown and bypass sections before wiring it.
void setup() {
  Serial.begin(9600);
  Serial.println("LM4871: bridged output, 2.0 V to 5.5 V supply. Wire the speaker between Vo1 and Vo2.");
}

void loop() {
  delay(1000);
}
