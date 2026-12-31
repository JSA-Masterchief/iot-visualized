// Auto night lamp on the Nucleo-64 L476RG.
// A BH1750 reads light on the I2C bus (D15 SCL, D14 SDA). The pot on A0 sets
// the threshold. In AUTO mode the lamp on D9 fades up as the light drops
// below the threshold. The button on D2 cycles AUTO, ON and OFF. The OLED
// shows the mode, the lux and the threshold.
#include <Wire.h>
#include <BH1750.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const int POT_PIN = A0;
const int MODE_BUTTON = 2;
const int LAMP_PIN = 9;
const int FADE_STEP = 5;                   // brightness steps per update
const unsigned long UPDATE_MS = 100;

enum Mode { AUTO, FORCE_ON, FORCE_OFF };
Mode mode = AUTO;

BH1750 lightMeter;
Adafruit_SSD1306 display(128, 32, &Wire, -1);

int brightness = 0;
float lux = 0;
float threshold = 50;
bool lastButton = HIGH;
unsigned long lastUpdate = 0;

const char* modeName() {
  if (mode == AUTO) return "AUTO";
  if (mode == FORCE_ON) return "ON";
  return "OFF";
}

int targetBrightness() {
  if (mode == FORCE_ON) return 255;
  if (mode == FORCE_OFF) return 0;
  // AUTO: full brightness at half the threshold, off at the threshold
  if (lux >= threshold) return 0;
  float dark = (threshold - lux) / threshold;      // 0 at threshold, 1 at zero lux
  return (int)constrain(dark * 255.0 * 1.5, 0, 255);
}

void draw() {
  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(1);
  display.setCursor(0, 0);
  display.print("MODE ");
  display.print(modeName());
  display.setCursor(0, 11);
  display.print("lux ");
  display.print(lux, 0);
  display.setCursor(0, 22);
  display.print("limit ");
  display.print(threshold, 0);
  display.display();
}

void setup() {
  Serial.begin(115200);
  pinMode(MODE_BUTTON, INPUT_PULLUP);
  pinMode(LAMP_PIN, OUTPUT);
  analogWrite(LAMP_PIN, 0);
  analogReadResolution(12);                  // 0..4095 for the pot map below

  Wire.begin();
  lightMeter.begin(BH1750::CONTINUOUS_HIGH_RES_MODE);
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
}

void loop() {
  bool button = digitalRead(MODE_BUTTON);
  if (button == LOW && lastButton == HIGH) {
    mode = (Mode)((mode + 1) % 3);
    delay(30);
  }
  lastButton = button;

  if (millis() - lastUpdate < UPDATE_MS) return;
  lastUpdate = millis();

  lux = lightMeter.readLightLevel();
  threshold = map(analogRead(POT_PIN), 0, 4095, 5, 200);

  int target = targetBrightness();
  if (brightness < target) brightness = min(target, brightness + FADE_STEP);
  if (brightness > target) brightness = max(target, brightness - FADE_STEP);
  analogWrite(LAMP_PIN, brightness);

  draw();
}
