// Soil dryness light on a Waveshare RP2350 Zero. Capacitive probe on GP26 (analog),
// LED on GP15. Calibrate AIR_RAW (dry air) and WATER_RAW (probe in water).
const int SOIL_PIN = 26;
const int LED_PIN = 15;
const int AIR_RAW = 2600;
const int WATER_RAW = 1200;
const int DRY_PERCENT = 30;

void setup() {
  pinMode(LED_PIN, OUTPUT);
  analogReadResolution(12);
  Serial.begin(115200);
}

int moisturePercent() {
  long sum = 0;
  for (int i = 0; i < 8; i++) sum += analogRead(SOIL_PIN);
  int pct = map(sum / 8, AIR_RAW, WATER_RAW, 0, 100);
  return constrain(pct, 0, 100);
}

void loop() {
  int pct = moisturePercent();
  bool dry = pct < DRY_PERCENT;
  digitalWrite(LED_PIN, dry ? HIGH : LOW);
  Serial.print(pct);
  Serial.println(dry ? "%  DRY" : "%");
  delay(500);
}
