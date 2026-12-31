// Sound level bar with peak hold on an ESP32-S3.
// Sound sensor analog output GPIO1, pot wiper GPIO2, peak-hold button GPIO42 to GND,
// 10-LED Grove stick on GPIO5, OLED on I2C (SDA GPIO10, SCL GPIO9).
#include <Wire.h>
#include <Adafruit_NeoPixel.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const int SOUND_PIN = 1;
const int POT_PIN = 2;
const int BUTTON_PIN = 42;
const int BAR_PIN = 5;
const int SDA_PIN = 10;
const int SCL_PIN = 9;
const int NUM_LEDS = 10;
const unsigned long PEAK_HOLD_MS = 4000;

Adafruit_NeoPixel bar(NUM_LEDS, BAR_PIN, NEO_GRB + NEO_KHZ800);
Adafruit_SSD1306 display(128, 32, &Wire, -1);
int quietLevel = 0;            // resting swing of the sensor, measured at start
int peak = 0;
unsigned long peakAt = 0;
bool lastButton = HIGH;
bool holdPeak = false;

// Peak-to-peak swing of the sensor over 40 ms. Louder sounds swing the output more.
int soundSwing() {
  int lo = 4095, hi = 0;
  unsigned long start = millis();
  while (millis() - start < 40) {
    int v = analogRead(SOUND_PIN);
    if (v < lo) lo = v;
    if (v > hi) hi = v;
  }
  return hi - lo;
}

int gainFromPot() {
  int raw = analogRead(POT_PIN);             // 0 to 4095
  return map(raw, 0, 4095, 1, 12);           // 1 = least sensitive, 12 = most
}

void setup() {
  Serial.begin(115200);
  analogReadResolution(12);
  bar.begin();
  bar.setBrightness(50);
  bar.clear();
  bar.show();
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  Wire.begin(SDA_PIN, SCL_PIN);
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  display.setTextColor(SSD1306_WHITE);
  long sum = 0;
  for (int i = 0; i < 40; i++) sum += soundSwing();   // about two seconds of quiet
  quietLevel = sum / 40;
}

void drawBar(int lit) {
  for (int i = 0; i < NUM_LEDS; i++) {
    uint32_t colour;
    if (i < NUM_LEDS / 2) colour = bar.Color(0, 200, 0);
    else if (i < NUM_LEDS * 4 / 5) colour = bar.Color(220, 160, 0);
    else colour = bar.Color(220, 0, 0);
    bar.setPixelColor(i, i < lit ? colour : bar.Color(0, 0, 0));
  }
  bar.show();
}

void loop() {
  bool button = digitalRead(BUTTON_PIN);
  if (lastButton == HIGH && button == LOW) {           // a press holds the peak for a while
    holdPeak = true;
    peakAt = millis();
    peak = 0;
  }
  lastButton = button;
  if (holdPeak && millis() - peakAt > PEAK_HOLD_MS) holdPeak = false;

  int gain = gainFromPot();
  int level = (soundSwing() - quietLevel) * gain;
  level = constrain(level, 0, 1000);
  int lit = map(level, 0, 1000, 0, NUM_LEDS);

  if (level > peak) peak = level;
  int shownPeak = map(peak, 0, 1000, 0, NUM_LEDS);
  drawBar(holdPeak ? max(lit, shownPeak) : lit);

  display.clearDisplay();
  display.setCursor(0, 0);
  display.print("level "); display.print(level / 10);
  display.print("  gain "); display.print(gain);
  display.setCursor(0, 16);
  display.print(holdPeak ? "PEAK HOLD " : "peak ");
  display.print(peak / 10);
  display.display();

  Serial.print("level "); Serial.print(level);
  Serial.print(" gain "); Serial.println(gain);
  delay(30);
}
