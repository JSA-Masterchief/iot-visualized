// Blind scheduler on the Pico. A4988: STEP GP10, DIR GP11 (EN, RST, SLP tied).
// DS3231 clock, BH1750 and OLED on I2C0 (SDA GP4, SCL GP5). Override button on GP14.
// The blind position is counted in steps: 0 = fully open, FULL_STEPS = fully closed.
#include <Wire.h>
#include <RTClib.h>
#include <BH1750.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const int STEP_PIN = 10;
const int DIR_PIN = 11;
const int BUTTON_PIN = 14;
const long FULL_STEPS = 2400;      // steps from open to closed: measure yours
const int OPEN_HOUR = 7;           // open at 07:30
const int OPEN_MIN = 30;
const int CLOSE_HOUR = 21;         // close at 21:00
const int SHADE_STEPS = 1200;      // half closed on bright afternoons
const float BRIGHT_LUX = 1500;
const unsigned long MOVE_US = 900; // time per step: larger is slower

RTC_DS3231 rtc;
BH1750 lightMeter;
Adafruit_SSD1306 display(128, 32, &Wire, -1);

long position = FULL_STEPS;       // assume closed at power-up
long target = FULL_STEPS;
bool lastButton = HIGH;
int lastDay = -1;
bool openedToday = false;
bool closedToday = false;

void moveToTarget() {
  if (position == target) return;
  digitalWrite(DIR_PIN, target > position ? HIGH : LOW);   // HIGH = closing
  digitalWrite(STEP_PIN, HIGH);
  delayMicroseconds(3);
  digitalWrite(STEP_PIN, LOW);
  position += (target > position) ? 1 : -1;
  delayMicroseconds(MOVE_US);
}

void drawScreen(DateTime now, float lux) {
  display.clearDisplay();
  display.setTextSize(1);
  display.setTextColor(SSD1306_WHITE);
  display.setCursor(0, 0);
  display.print(now.timestamp(DateTime::TIMESTAMP_TIME));
  display.print("  ");
  display.print(lux, 0);
  display.print(" lx");
  display.setCursor(0, 12);
  if (position == 0) display.print("Blind: OPEN");
  else if (position >= FULL_STEPS) display.print("Blind: CLOSED");
  else display.print("Blind: part way");
  display.setCursor(0, 23);
  display.print(target == position ? "Holding" : "Moving...");
  display.display();
}

void setup() {
  pinMode(STEP_PIN, OUTPUT);
  pinMode(DIR_PIN, OUTPUT);
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  digitalWrite(STEP_PIN, LOW);

  Serial.begin(115200);
  Wire.setSDA(4);
  Wire.setSCL(5);
  Wire.begin();
  if (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
    while (true) delay(1000);
  }
  if (!rtc.begin()) {
    Serial.println("No DS3231 found.");
    while (true) delay(1000);
  }
  if (rtc.lostPower()) rtc.adjust(DateTime(F(__DATE__), F(__TIME__)));
  lightMeter.begin(BH1750::CONTINUOUS_HIGH_RES_MODE);
}

void loop() {
  DateTime now = rtc.now();
  float lux = lightMeter.readLightLevel();

  if (now.day() != lastDay) {       // new day: allow one open and one close
    lastDay = now.day();
    openedToday = false;
    closedToday = false;
  }

  bool minutesNow = now.hour() * 60 + now.minute() >= OPEN_HOUR * 60 + OPEN_MIN;
  if (!openedToday && minutesNow && now.hour() < CLOSE_HOUR) {
    target = 0;
    openedToday = true;
  }
  if (!closedToday && now.hour() >= CLOSE_HOUR) {
    target = FULL_STEPS;
    closedToday = true;
  }
  if (openedToday && !closedToday && now.hour() >= 13 && now.hour() < 18 && lux > BRIGHT_LUX) {
    target = SHADE_STEPS;           // bright afternoon: shade
  }

  bool b = digitalRead(BUTTON_PIN);
  if (lastButton == HIGH && b == LOW) {
    target = (position == 0) ? FULL_STEPS : 0;   // manual toggle
    delay(30);
  }
  lastButton = b;

  // Move in short bursts so the button and the screen stay responsive.
  for (int i = 0; i < 200 && position != target; i++) moveToTarget();

  drawScreen(now, lux);
  Serial.print(now.timestamp());
  Serial.print(" lux ");
  Serial.print(lux, 0);
  Serial.print(" pos ");
  Serial.println(position);
  delay(200);
}
