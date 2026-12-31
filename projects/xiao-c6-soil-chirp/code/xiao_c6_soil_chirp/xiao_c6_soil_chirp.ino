// Thirsty plant chirp on a XIAO ESP32-C6: soil sensor SIG on D0 (ADC), passive buzzer on D1.
const int SOIL_PIN = D0;
const int BUZZ_PIN = D1;
const int DRY_PERCENT = 30;      // below this the plant asks for water
const int AIR_RAW = 2800;        // reading in dry air (calibrate)
const int WET_RAW = 1400;        // reading in water (calibrate)
unsigned long lastChirp = 0;

int moisturePercent() {
  long sum = 0;
  for (int i = 0; i < 8; i++) sum += analogRead(SOIL_PIN);
  return constrain(map(sum / 8, AIR_RAW, WET_RAW, 0, 100), 0, 100);
}

void chirpTwice() {
  tone(BUZZ_PIN, 2400, 120);
  delay(180);
  tone(BUZZ_PIN, 2400, 120);
  delay(150);
  noTone(BUZZ_PIN);
}

void setup() {
  Serial.begin(115200);
  analogReadResolution(12);
}

void loop() {
  int pct = moisturePercent();
  Serial.print("moisture "); Serial.print(pct); Serial.println(" %");
  if (pct < DRY_PERCENT && millis() - lastChirp > 10000) {
    chirpTwice();
    lastChirp = millis();
  }
  delay(3000);
}
