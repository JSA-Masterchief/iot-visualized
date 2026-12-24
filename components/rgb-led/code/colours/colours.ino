// Common-cathode RGB LED: fade around the colour wheel.
// Wiring: D9 -> 220 Ohm -> R, D10 -> 220 Ohm -> G, D11 -> 220 Ohm -> B, longest lead -> GND

const int R = 9, G = 10, B = 11;

void setColour(int r, int g, int b) {
  analogWrite(R, r);
  analogWrite(G, g);
  analogWrite(B, b);
}

void setup() {
  pinMode(R, OUTPUT); pinMode(G, OUTPUT); pinMode(B, OUTPUT);
}

void loop() {
  for (int i = 0; i < 256; i++) { setColour(255 - i, i, 0); delay(8); }   // red -> green
  for (int i = 0; i < 256; i++) { setColour(0, 255 - i, i); delay(8); }   // green -> blue
  for (int i = 0; i < 256; i++) { setColour(i, 0, 255 - i); delay(8); }   // blue -> red
}
