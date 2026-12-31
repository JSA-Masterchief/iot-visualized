// Bike speedometer on a SparkFun Thing Plus ESP32.
// Hall sensor on GPIO13 (one magnet per wheel turn), OLED on the I2C bus
// (SDA and SCL as labelled on the board), button on GPIO27, buzzer on GPIO33,
// blink LED on GPIO14. The odometer is saved in flash (Preferences).

#include <Wire.h>
#include <Preferences.h>
#include <Adafruit_SSD1306.h>

const int HALL_PIN = 13;
const int BTN_PIN = 27;
const int BUZZ_PIN = 33;
const int LED_PIN = 14;
const float WHEEL_MM = 2105.0;      // wheel circumference
const unsigned long STOP_MS = 3000; // no pulse for this long means stopped

Adafruit_SSD1306 display(128, 32, &Wire, -1);
Preferences prefs;

volatile unsigned long lastPulseUs = 0;
volatile unsigned long periodUs = 0;
volatile unsigned long pulses = 0;

unsigned long tripMm = 0;     // trip distance in millimetres
unsigned long odoMm = 0;      // odometer in millimetres
int page = 0;
bool lastBtn = HIGH;
unsigned long pressStart = 0;
unsigned long lastDraw = 0;

void IRAM_ATTR onPulse() {
  unsigned long now = micros();
  unsigned long gap = now - lastPulseUs;
  if (gap > 20000UL) {               // ignore bounces under 20 ms
    periodUs = gap;
    lastPulseUs = now;
    pulses++;
  }
}

float speedKmh() {
  if (lastPulseUs == 0 || micros() - lastPulseUs > STOP_MS * 1000UL) return 0;
  return (WHEEL_MM / 1000.0) * 3600.0 / (periodUs / 1000000.0) / 1000.0;
}

float tripKm() { return tripMm / 1000000.0; }

void beep(int freq, int ms) {
  ledcWriteTone(BUZZ_PIN, freq);
  delay(ms);
  ledcWriteTone(BUZZ_PIN, 0);
}

void drawPage() {
  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(1);
  display.setCursor(0, 0);
  if (page == 0) {
    display.print("SPEED");
    display.setTextSize(2);
    display.setCursor(0, 11);
    display.print(speedKmh(), 1);
    display.setTextSize(1);
    display.print(" km/h");
  } else if (page == 1) {
    display.print("TRIP");
    display.setTextSize(2);
    display.setCursor(0, 11);
    display.print(tripKm(), 2);
    display.setTextSize(1);
    display.print(" km");
  } else {
    display.print("ODOMETER");
    display.setTextSize(2);
    display.setCursor(0, 11);
    display.print(odoMm / 1000000.0, 1);
    display.setTextSize(1);
    display.print(" km");
  }
  display.display();
}

void setup() {
  Serial.begin(115200);
  pinMode(HALL_PIN, INPUT_PULLUP);
  pinMode(BTN_PIN, INPUT_PULLUP);
  pinMode(LED_PIN, OUTPUT);
  ledcAttach(BUZZ_PIN, 2000, 8);
  ledcWriteTone(BUZZ_PIN, 0);

  Wire.begin();
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);

  prefs.begin("bike", false);
  odoMm = prefs.getULong("odo", 0);
  attachInterrupt(digitalPinToInterrupt(HALL_PIN), onPulse, FALLING);
}

void loop() {
  // Turn new pulses into trip and odometer distance.
  static unsigned long lastPulses = 0;
  unsigned long p = pulses;
  if (p != lastPulses) {
    unsigned long newPulses = p - lastPulses;
    lastPulses = p;
    unsigned long addMm = newPulses * (unsigned long)WHEEL_MM;
    tripMm += addMm;
    unsigned long before = odoMm;
    odoMm += addMm;
    digitalWrite(LED_PIN, HIGH);
    if (odoMm / 100000 != before / 100000) prefs.putULong("odo", odoMm);   // save every 100 m
  } else {
    digitalWrite(LED_PIN, LOW);
  }

  bool b = digitalRead(BTN_PIN);
  if (lastBtn == HIGH && b == LOW) pressStart = millis();
  if (lastBtn == LOW && b == HIGH) {
    unsigned long held = millis() - pressStart;
    if (held >= 2000) {
      tripMm = 0;
      beep(2200, 120);
    } else {
      page = (page + 1) % 3;
    }
  }
  lastBtn = b;

  if (millis() - lastDraw > 250) {
    lastDraw = millis();
    drawPage();
  }
  delay(5);
}
