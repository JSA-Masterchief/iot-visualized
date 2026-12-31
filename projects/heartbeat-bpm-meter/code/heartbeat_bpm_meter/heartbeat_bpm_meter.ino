// Heartbeat meter: DFRobot SEN0213 analog output on A0, 16x2 LCD (0x27), LED on D13.
// Beats are the peaks of the signal, found against a threshold that follows the signal.

#include <Wire.h>
#include <LiquidCrystal_I2C.h>

LiquidCrystal_I2C lcd(0x27, 16, 2);

const int PIN_HR = A0;
const int PIN_LED = 13;

const float THRESHOLD_FRACTION = 0.6;   // a beat is the signal rising past this share of its recent range
const unsigned long MIN_GAP_MS = 300;   // ignore anything closer than this (over 200 BPM)
const int GAP_COUNT = 4;                // average the last four gaps

float smooth = 0;
float recentMin = 1023;
float recentMax = 0;
bool above = false;
unsigned long lastBeatMs = 0;
unsigned long gaps[GAP_COUNT];
int gapIndex = 0;
int gapsSeen = 0;
int bpm = 0;
unsigned long lastScreenMs = 0;
unsigned long startMs = 0;

void setup() {
  pinMode(PIN_LED, OUTPUT);
  digitalWrite(PIN_LED, LOW);
  Serial.begin(9600);
  lcd.init();
  lcd.backlight();
  lcd.print("Heart rate");
  lcd.setCursor(0, 1);
  lcd.print("hold still...");
  startMs = millis();
  recentMin = analogRead(PIN_HR);
  recentMax = recentMin + 1;
}

void recordBeat(unsigned long now) {
  if (lastBeatMs != 0) {
    unsigned long gap = now - lastBeatMs;
    Serial.print("beat, gap ms: ");
    Serial.println(gap);
    gaps[gapIndex] = gap;
    gapIndex = (gapIndex + 1) % GAP_COUNT;
    if (gapsSeen < GAP_COUNT) gapsSeen++;

    if (gapsSeen >= 2) {
      unsigned long total = 0;
      for (int i = 0; i < gapsSeen; i++) total += gaps[i];
      bpm = 60000UL * gapsSeen / total;
    }
  }
  lastBeatMs = now;
  digitalWrite(PIN_LED, HIGH);
}

void loop() {
  int raw = analogRead(PIN_HR);
  smooth = smooth * 0.8 + raw * 0.2;             // small smoothing against jitter

  // the recent range slowly shrinks toward the signal, so the threshold follows changes
  recentMin = min(recentMin + 0.001, smooth);
  recentMax = max(recentMax - 0.001, smooth);
  if (recentMax - recentMin < 4) recentMax = recentMin + 4;

  float threshold = recentMin + (recentMax - recentMin) * THRESHOLD_FRACTION;
  unsigned long now = millis();

  if (!above && smooth > threshold) {
    above = true;
    if (now - lastBeatMs > MIN_GAP_MS) {
      recordBeat(now);
    }
  } else if (above && smooth < threshold) {
    above = false;
  }

  if (now - lastBeatMs > 120) digitalWrite(PIN_LED, LOW);

  if (now - lastScreenMs > 500) {
    lastScreenMs = now;
    lcd.setCursor(0, 0);
    if (gapsSeen < 2) {
      lcd.print("Measuring...    ");
    } else {
      lcd.print("BPM ");
      lcd.print(bpm);
      lcd.print("        ");
    }
    lcd.setCursor(0, 1);
    lcd.print("signal ");
    lcd.print((int)smooth);
    lcd.print("        ");
  }
  delay(5);
}
