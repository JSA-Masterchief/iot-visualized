// Pot dimmer with a blink mode on a Waveshare ESP32-S3-Pico: pot wiper GP6 (ADC), LED GP11 (through 220 Ohm), mode button GP13 to GND.
const int POT_PIN = 6;
const int LED_PIN = 11;
const int BUTTON_PIN = 13;
const int PWM_HZ = 5000;

bool blinkMode = false;
bool lastButton = HIGH;
bool blinkOn = false;
unsigned long lastToggle = 0;

void setup() {
  Serial.begin(115200);
  analogReadResolution(12);
  ledcAttach(LED_PIN, PWM_HZ, 8);
  pinMode(BUTTON_PIN, INPUT_PULLUP);
}

void loop() {
  bool button = digitalRead(BUTTON_PIN);
  if (lastButton == HIGH && button == LOW) {
    blinkMode = !blinkMode;
    delay(30);
  }
  lastButton = button;

  int raw = analogRead(POT_PIN);                   // 0 to 4095
  int brightness = map(raw, 0, 4095, 0, 255);
  if (brightness < 8) brightness = 0;              // fully down means off

  if (!blinkMode) {
    ledcWrite(LED_PIN, brightness);
  } else {
    if (millis() - lastToggle >= 250) {            // toggles every 250 ms: 2 Hz blink
      blinkOn = !blinkOn;
      lastToggle = millis();
    }
    ledcWrite(LED_PIN, blinkOn ? brightness : 0);
  }
  Serial.print(blinkMode ? "blink " : "steady ");
  Serial.println(brightness);
  delay(20);
}
