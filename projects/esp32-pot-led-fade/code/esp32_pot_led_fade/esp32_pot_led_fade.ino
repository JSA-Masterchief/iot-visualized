// Pot LED dimmer: a potentiometer on GPIO34 (ADC1) sets the PWM duty of an LED on GPIO26.
// Wiring: pot ends to GND and 3V3, wiper to GPIO34. LED anode to GPIO26 through 220 Ohm, cathode to GND.
const int POT_PIN = 34;
const int LED_PIN = 26;
const int PWM_HZ = 5000;

void setup() {
  Serial.begin(115200);
  ledcAttach(LED_PIN, PWM_HZ, 8);   // 8-bit duty, 0 to 255
}

void loop() {
  int raw = analogRead(POT_PIN);    // 0 to 4095 (12-bit)
  int duty = raw / 16;              // 0 to 255
  ledcWrite(LED_PIN, duty);

  Serial.print("Raw ");
  Serial.print(raw);
  Serial.print("  duty ");
  Serial.println(duty);
  delay(100);
}
