// Soil moisture on the Pico's ADC0 (GP26). Prints a 0-100 % reading and lights an LED when dry.
// Wiring: probe GND to GND, VCC to 3V3, SIG to GP26. LED anode to GP15 through 220 Ohm, cathode to GND.
// Calibrate: AIR_RAW is the reading in dry air, WATER_RAW the reading in water. The numbers
// below are placeholders; measure your own probe and replace them.

const int SOIL_PIN = 26;       // ADC0
const int LED_PIN = 15;
const int AIR_RAW = 3000;      // 0 % (placeholder)
const int WATER_RAW = 1500;    // 100 % (placeholder)
const int DRY_PERCENT = 30;

void setup() {
  Serial.begin(115200);
  analogReadResolution(12);    // 0..4095
  pinMode(LED_PIN, OUTPUT);
}

void loop() {
  int raw = analogRead(SOIL_PIN);
  int pct = map(raw, AIR_RAW, WATER_RAW, 0, 100);   // map runs backwards: more water, lower volts
  pct = constrain(pct, 0, 100);

  bool dry = pct < DRY_PERCENT;
  digitalWrite(LED_PIN, dry ? HIGH : LOW);

  Serial.print("raw ");
  Serial.print(raw);
  Serial.print("  moisture ");
  Serial.print(pct);
  Serial.print(" %");
  Serial.println(dry ? "  DRY" : "");

  delay(1000);
}
