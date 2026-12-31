// Heat warning with a TMP36 on a LOLIN C3 Mini: TMP36 VOUT on pin 0 (ADC), passive buzzer on pin 4.
const int TEMP_PIN = 0;
const int BUZZ_PIN = 4;
const float WARN_C = 30.0;
unsigned long lastBeep = 0;

float readCelsius() {
  long sum = 0;
  for (int i = 0; i < 8; i++) sum += analogRead(TEMP_PIN);
  float volts = (sum / 8.0) * 3.3 / 4095.0;
  return (volts - 0.5) * 100.0;        // TMP36: 500 mV at 0 C, 10 mV per degree
}

void setup() {
  Serial.begin(115200);
  analogReadResolution(12);
}

void loop() {
  float c = readCelsius();
  Serial.print("temperature ");
  Serial.print(c, 1);
  Serial.println(" C");
  if (c > WARN_C && millis() - lastBeep > 2000) {
    tone(BUZZ_PIN, 1800, 300);
    lastBeep = millis();
  }
  delay(1000);
}
