// This part is NOT wired to the Uno in this sketch.
// Use a multimeter (diode test) to check its polarity and forward drop before you build a circuit with it.
// The sketch only starts the serial port so the monitor stays quiet.

void setup() {
  Serial.begin(9600);
  Serial.println("Not wired to the Uno. Check polarity with a multimeter diode test.");
}

void loop() {
  delay(5000);
}
