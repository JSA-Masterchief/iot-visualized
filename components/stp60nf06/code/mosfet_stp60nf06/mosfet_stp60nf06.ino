// This MOSFET is NOT wired to the Uno.
// Its datasheet gives RDS(on) only at 10 V gate drive, so a 5 V pin does not fully turn it on.
// Use a logic-level MOSFET for direct drive from the Uno, or a gate driver stage that gives 10 V.

void setup() {
  Serial.begin(9600);
  Serial.println("STP60NF06 is not driven from the Uno. See the part's gotchas.");
}

void loop() {
  delay(5000);
}
