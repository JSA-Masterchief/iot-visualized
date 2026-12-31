// Noise monitor on the Adafruit QT Py SAMD21.
// The DFRobot sound sensor on A0 is sampled for one second at a time.
// The peak-to-peak swing around its resting level is the loudness, shown
// as a bar on the OLED. The peak value holds until reset (A2). A loud room
// for three seconds lights the LED on A1 and sounds the buzzer on A3.
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const int SOUND_PIN = A0;
const int RESET_BUTTON = A2;
const int BUZZER_PIN = A3;
const int LED_PIN = A1;
const int NOISE_LIMIT = 120;          // ADC counts of swing that count as loud
const unsigned long LOUD_MS = 3000;

Adafruit_SSD1306 display(128, 32, &Wire, -1);

int peakLevel = 0;
unsigned long loudSince = 0;
bool alarmOn = false;
bool lastReset = HIGH;

int sampleSwing() {
  int lo = 1023, hi = 0;
  unsigned long start = millis();
  while (millis() - start < 100) {        // 100 ms window
    int v = analogRead(SOUND_PIN);
    if (v < lo) lo = v;
    if (v > hi) hi = v;
  }
  return hi - lo;
}

void draw(int level) {
  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(1);
  display.setCursor(0, 0);
  display.print("NOISE ");
  display.print(level);
  display.print("  PEAK ");
  display.print(peakLevel);

  int bar = map(constrain(level, 0, 400), 0, 400, 0, 124);
  display.drawRect(0, 18, 128, 10, SSD1306_WHITE);
  display.fillRect(2, 20, bar, 6, SSD1306_WHITE);
  display.display();
}

void setup() {
  Serial.begin(115200);
  pinMode(RESET_BUTTON, INPUT_PULLUP);
  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(LED_PIN, OUTPUT);
  analogReadResolution(10);

  Wire.begin();
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
}

void loop() {
  bool reset = digitalRead(RESET_BUTTON);
  if (reset == LOW && lastReset == HIGH) {
    peakLevel = 0;
    delay(30);
  }
  lastReset = reset;

  int level = sampleSwing();
  if (level > peakLevel) peakLevel = level;

  if (level > NOISE_LIMIT) {
    if (loudSince == 0) loudSince = millis();
    if (!alarmOn && millis() - loudSince >= LOUD_MS) {
      alarmOn = true;
    }
  } else {
    loudSince = 0;
    if (alarmOn && level < NOISE_LIMIT / 2) alarmOn = false;
  }

  digitalWrite(LED_PIN, alarmOn ? HIGH : LOW);
  if (alarmOn) {
    tone(BUZZER_PIN, 1800, 150);
  }

  draw(level);
  Serial.println(level);
}
