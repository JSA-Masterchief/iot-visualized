// Soil level lights on an M5Stamp C3: soil sensor SIG on G1 (ADC), LEDs on G4, G5, G6 (through 220 Ohm).
const int SOIL_PIN = 1;
const int LEDS[3] = {4, 5, 6};
const int AIR_RAW = 2800;      // reading in dry air (calibrate)
const int WET_RAW = 1400;      // reading in water (calibrate)

int moisturePercent() {
  long sum = 0;
  for (int i = 0; i < 8; i++) sum += analogRead(SOIL_PIN);
  return constrain(map(sum / 8, AIR_RAW, WET_RAW, 0, 100), 0, 100);
}

void setup() {
  Serial.begin(115200);
  analogReadResolution(12);
  for (int i = 0; i < 3; i++) pinMode(LEDS[i], OUTPUT);
}

void loop() {
  int pct = moisturePercent();
  int steps = (pct * 3) / 100;                       // 0 to 3 LEDs
  for (int i = 0; i < 3; i++) digitalWrite(LEDS[i], steps > i ? HIGH : LOW);
  Serial.print("moisture "); Serial.print(pct); Serial.println(" %");
  delay(2000);
}
