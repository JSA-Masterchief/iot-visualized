// SparkFun Opto-isolator breakout: switch the isolated side on and off from a pin, no library.
// Wiring: IN1 -> D8, GND (input side) -> GND. Leave the high-voltage side (HV, HVG, OUT1, OUT2) to your own supply and load.
// The transistors on the board undo the optocoupler's inversion, so HIGH on IN1 gives a high OUT1 (product page).

const int IN1 = 8;

void setup() {
  pinMode(IN1, OUTPUT);
}

void loop() {
  digitalWrite(IN1, HIGH);
  delay(1000);
  digitalWrite(IN1, LOW);
  delay(1000);
}
