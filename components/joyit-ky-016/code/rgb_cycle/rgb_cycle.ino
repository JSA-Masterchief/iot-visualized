// Show a colour on the KY-016 common-cathode RGB LED with PWM on D9 (red), D10 (green) and D11 (blue).
// Common cathode: the GND pin is the shared cathode, so a HIGH (full PWM) pin lights that colour.
const int RED_PIN = 9;
const int GREEN_PIN = 10;
const int BLUE_PIN = 11;

void setColour(int r, int g, int b) {
  analogWrite(RED_PIN, r);
  analogWrite(GREEN_PIN, g);
  analogWrite(BLUE_PIN, b);
}

void setup() {
  pinMode(RED_PIN, OUTPUT);
  pinMode(GREEN_PIN, OUTPUT);
  pinMode(BLUE_PIN, OUTPUT);
}

void loop() {
  setColour(255, 0, 0);
  delay(1000);
  setColour(0, 255, 0);
  delay(1000);
  setColour(0, 0, 255);
  delay(1000);
  setColour(255, 255, 255);
  delay(1000);
}
