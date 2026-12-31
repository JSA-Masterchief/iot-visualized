// RGB colour mixer on the Pico. Three potentiometer wipers on ADC0, ADC1, ADC2
// (GP26, GP27, GP28). The common-cathode RGB LED uses PWM on GP10 (red),
// GP11 (green) and GP12 (blue).
const int RED_POT = 26, GREEN_POT = 27, BLUE_POT = 28;
const int RED_LED = 10, GREEN_LED = 11, BLUE_LED = 12;

void setup() {
  analogReadResolution(10);     // 0 to 1023 from each knob
  analogWriteRange(255);        // PWM 0 to 255 on each LED
  pinMode(RED_LED, OUTPUT);
  pinMode(GREEN_LED, OUTPUT);
  pinMode(BLUE_LED, OUTPUT);
  Serial.begin(115200);
}

void loop() {
  int r = analogRead(RED_POT) / 4;     // 1023 -> 255
  int g = analogRead(GREEN_POT) / 4;
  int b = analogRead(BLUE_POT) / 4;

  analogWrite(RED_LED, r);
  analogWrite(GREEN_LED, g);
  analogWrite(BLUE_LED, b);

  Serial.print("R ");
  Serial.print(r);
  Serial.print("  G ");
  Serial.print(g);
  Serial.print("  B ");
  Serial.println(b);
  delay(100);
}
