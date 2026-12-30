// The fan is wired straight to the Uno's 5 V and GND pins, so it runs whenever the board is powered.
// Nothing to program: this sketch only prints a reminder.

void setup() {
  Serial.begin(9600);
  Serial.println("Fan is powered from the 5 V pin (0.2 A).");
}

void loop() {
  delay(1000);
}
