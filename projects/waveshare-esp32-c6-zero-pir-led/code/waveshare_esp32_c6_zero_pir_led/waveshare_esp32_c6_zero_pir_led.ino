// Motion LED on a Waveshare ESP32-C6-Zero: PIR on GP14, LED on GP18 (through 220 Ohm).
const int PIR_PIN = 14;
const int LED_PIN = 18;
const unsigned long ON_MS = 10000;
const unsigned long SETTLE_MS = 30000;
unsigned long lastMotion = 0;

void setup() {
  Serial.begin(115200);
  pinMode(PIR_PIN, INPUT);
  pinMode(LED_PIN, OUTPUT);
  delay(SETTLE_MS);
}

void loop() {
  if (digitalRead(PIR_PIN) == HIGH) {
    if (lastMotion == 0 || millis() - lastMotion > 100) Serial.println("motion");
    lastMotion = millis();
  }
  bool on = lastMotion != 0 && millis() - lastMotion < ON_MS;
  digitalWrite(LED_PIN, on ? HIGH : LOW);
  delay(50);
}
