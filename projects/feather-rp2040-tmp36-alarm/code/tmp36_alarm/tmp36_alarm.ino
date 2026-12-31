// Temperature alarm on an Adafruit Feather RP2040. TMP36 on A0 (VOUT), LED on D5,
// buzzer on D6. The TMP36 gives 500 mV at 0 C and 10 mV per degree.
const int TMP_PIN = A0;
const int LED_PIN = D5;
const int BUZZER_PIN = D6;
const float ALARM_C = 28.0;
const float VREF = 3.3;

void setup() {
  pinMode(LED_PIN, OUTPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  analogReadResolution(10);
  Serial.begin(115200);
}

float readCelsius() {
  long sum = 0;
  for (int i = 0; i < 16; i++) sum += analogRead(TMP_PIN);
  float volts = (sum / 16.0) * VREF / 1023.0;
  return (volts - 0.5) * 100.0;
}

void loop() {
  float c = readCelsius();
  bool hot = c > ALARM_C;
  digitalWrite(LED_PIN, hot ? HIGH : LOW);
  if (hot) {
    tone(BUZZER_PIN, 2200, 150);
  } else {
    noTone(BUZZER_PIN);
  }
  Serial.print(c, 1);
  Serial.println(hot ? " C  HOT" : " C");
  delay(1000);
}
