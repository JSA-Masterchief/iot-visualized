// Automatic watering on the Pico. Soil probe on ADC0 (GP26). TB6612 channel 1:
// DIR1 GP10, PWM1 GP11, pump on M1. Manual button on GP14. OLED on I2C0 (GP4, GP5).
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const int SOIL_PIN = 26;
const int DIR1 = 10;
const int PWM1 = 11;
const int BUTTON_PIN = 14;
const int AIR_RAW = 2600;      // calibrate: probe in dry air
const int WATER_RAW = 1200;    // calibrate: probe in water
const int DRY_PERCENT = 35;
const int PUMP_SPEED = 180;    // 0 to 255, keeps the 3 V pump gentle
const unsigned long WATER_MS = 4000;
const unsigned long COOLDOWN_MS = 300000UL;   // 5 minutes between automatic waterings

Adafruit_SSD1306 display(128, 32, &Wire, -1);

bool pumping = false;
unsigned long pumpStop = 0;
unsigned long lastWater = 0;
bool lastButton = HIGH;

int soilPercent() {
  long sum = 0;
  for (int i = 0; i < 8; i++) sum += analogRead(SOIL_PIN);
  int pct = map(sum / 8, AIR_RAW, WATER_RAW, 0, 100);
  return constrain(pct, 0, 100);
}

void startPump() {
  digitalWrite(DIR1, HIGH);          // forward on channel 1
  analogWrite(PWM1, PUMP_SPEED);
  pumping = true;
  pumpStop = millis() + WATER_MS;
  lastWater = millis();
}

void stopPump() {
  analogWrite(PWM1, 0);
  pumping = false;
}

void drawScreen(int soil) {
  display.clearDisplay();
  display.setTextSize(1);
  display.setTextColor(SSD1306_WHITE);
  display.setCursor(0, 0);
  display.print("Soil ");
  display.print(soil);
  display.print("%");
  display.setCursor(0, 11);
  if (pumping) {
    display.print("PUMP running");
  } else if (lastWater != 0 && millis() - lastWater < COOLDOWN_MS) {
    unsigned long left = (COOLDOWN_MS - (millis() - lastWater)) / 1000;
    display.print("Cooldown ");
    display.print(left);
    display.print(" s");
  } else {
    display.print("Ready");
  }
  display.setCursor(0, 22);
  display.print("Press button to water");
  display.display();
}

void setup() {
  pinMode(DIR1, OUTPUT);
  pinMode(PWM1, OUTPUT);
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  analogWrite(PWM1, 0);
  analogReadResolution(12);

  Wire.setSDA(4);
  Wire.setSCL(5);
  Wire.begin();
  if (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
    while (true) delay(1000);
  }
}

void loop() {
  int soil = soilPercent();
  bool b = digitalRead(BUTTON_PIN);

  if (pumping && millis() >= pumpStop) stopPump();

  if (!pumping) {
    bool manual = (lastButton == HIGH && b == LOW);
    bool due = soil < DRY_PERCENT && (lastWater == 0 || millis() - lastWater >= COOLDOWN_MS);
    if (manual || due) startPump();
  }
  lastButton = b;

  drawScreen(soil);
  Serial.print("soil ");
  Serial.print(soil);
  Serial.println(pumping ? "  pumping" : "");
  delay(200);
}
