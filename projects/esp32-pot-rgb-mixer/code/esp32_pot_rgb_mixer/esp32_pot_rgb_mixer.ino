// RGB colour mixer with three knobs, on an ESP32 DevKitM-1.
// Knob wipers: red GPIO36, green GPIO39, blue GPIO34 (input-only ADC pins).
// RGB LED (common cathode): red GPIO25, green GPIO26, blue GPIO27.

const int RED_KNOB = 36, GREEN_KNOB = 39, BLUE_KNOB = 34;
const int R_PIN = 25, G_PIN = 26, B_PIN = 27;

void setup() {
  Serial.begin(115200);
  analogReadResolution(12);
  ledcAttach(R_PIN, 5000, 8);
  ledcAttach(G_PIN, 5000, 8);
  ledcAttach(B_PIN, 5000, 8);
}

void loop() {
  int r = map(analogRead(RED_KNOB), 0, 4095, 0, 255);
  int g = map(analogRead(GREEN_KNOB), 0, 4095, 0, 255);
  int b = map(analogRead(BLUE_KNOB), 0, 4095, 0, 255);

  ledcWrite(R_PIN, r);
  ledcWrite(G_PIN, g);
  ledcWrite(B_PIN, b);

  Serial.printf("R=%3d G=%3d B=%3d\n", r, g, b);
  delay(50);
}
