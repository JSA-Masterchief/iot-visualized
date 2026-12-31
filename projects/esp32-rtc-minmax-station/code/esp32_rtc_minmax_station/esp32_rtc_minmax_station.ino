// Weather station with day minimum and maximum, time-stamped by a DS3231.
// I2C on GPIO21 (SDA) and GPIO22 (SCL): DS3231 0x68, BME280 0x77, OLED 0x3C.
// Button on GPIO17, alarm LED on GPIO14, passive buzzer on GPIO13.

#include <Wire.h>
#include <Adafruit_BME280.h>
#include <Adafruit_SSD1306.h>

const int SDA_PIN = 21;
const int SCL_PIN = 22;
const int BTN_PIN = 17;
const int LED_PIN = 14;
const int BUZZ_PIN = 13;
const float HOT_C = 30.0;
const unsigned long SAMPLE_MS = 10000;   // one reading every 10 seconds
const uint8_t DS3231_ADDR = 0x68;

struct DT { int y, mo, d, h, mi, s; };

Adafruit_BME280 bme;
Adafruit_SSD1306 display(128, 32, &Wire, -1);

DT now;
float tNow = 0, hNow = 0;
float tMin = 1000, tMax = -1000;
int minH = 0, minM = 0, maxH = 0, maxM = 0;
int curDay = -1;
int page = 0;
unsigned long lastSample = 0;
bool lastBtn = HIGH;

uint8_t bcd2dec(uint8_t b) { return (b >> 4) * 10 + (b & 0x0F); }
uint8_t dec2bcd(uint8_t d) { return ((d / 10) << 4) | (d % 10); }

bool readRtc(DT &t) {
  Wire.beginTransmission(DS3231_ADDR);
  Wire.write(0x00);
  if (Wire.endTransmission() != 0) return false;
  if (Wire.requestFrom(DS3231_ADDR, (uint8_t)7) != 7) return false;
  t.s = bcd2dec(Wire.read() & 0x7F);
  t.mi = bcd2dec(Wire.read());
  t.h = bcd2dec(Wire.read() & 0x3F);
  Wire.read();                       // day of week, not used
  t.d = bcd2dec(Wire.read());
  t.mo = bcd2dec(Wire.read() & 0x1F);
  t.y = 2000 + bcd2dec(Wire.read());
  return true;
}

void writeRtc(const DT &t) {
  Wire.beginTransmission(DS3231_ADDR);
  Wire.write(0x00);
  Wire.write(dec2bcd(t.s));
  Wire.write(dec2bcd(t.mi));
  Wire.write(dec2bcd(t.h));
  Wire.write(dec2bcd(1));
  Wire.write(dec2bcd(t.d));
  Wire.write(dec2bcd(t.mo));
  Wire.write(dec2bcd(t.y - 2000));
  Wire.endTransmission();
}

// The compile date and time, in the form __DATE__ "Dec 31 2026" and __TIME__ "12:34:56".
DT compileTime() {
  const char *months = "JanFebMarAprMayJunJulAugSepOctNovDec";
  char m[4];
  int d = 1, y = 2026, h = 0, mi = 0, s = 0;
  sscanf(__DATE__, "%3s %d %d", m, &d, &y);
  sscanf(__TIME__, "%d:%d:%d", &h, &mi, &s);
  int mo = (strstr(months, m) - months) / 3 + 1;
  DT t = {y, mo, d, h, mi, s};
  return t;
}

void drawPage() {
  char line[32];
  display.clearDisplay();
  display.setTextSize(1);
  display.setTextColor(SSD1306_WHITE);
  if (page == 0) {
    snprintf(line, sizeof(line), "Now %.1f C  %.0f%%", tNow, hNow);
    display.setCursor(0, 0);  display.print(line);
    snprintf(line, sizeof(line), "Time %02d:%02d:%02d", now.h, now.mi, now.s);
    display.setCursor(0, 12); display.print(line);
    snprintf(line, sizeof(line), "Date %04d-%02d-%02d", now.y, now.mo, now.d);
    display.setCursor(0, 24); display.print(line);
  } else if (page == 1) {
    snprintf(line, sizeof(line), "Min %.1f C at %02d:%02d", tMin, minH, minM);
    display.setCursor(0, 0);  display.print(line);
    snprintf(line, sizeof(line), "Max %.1f C at %02d:%02d", tMax, maxH, maxM);
    display.setCursor(0, 12); display.print(line);
    display.setCursor(0, 24); display.print("Press for next page");
  } else {
    display.setCursor(0, 0);  display.print("Samples every 10 s");
    display.setCursor(0, 12); display.print("Hot limit ");
    display.print(HOT_C, 0);
    display.print(" C");
    display.setCursor(0, 24); display.print("Hold btn at boot = set clock");
  }
  display.display();
}

void sample() {
  tNow = bme.readTemperature();
  hNow = bme.readHumidity();
  if (now.d != curDay) {            // a new day: start the min and max again
    curDay = now.d;
    tMin = 1000; tMax = -1000;
  }
  if (tNow < tMin) { tMin = tNow; minH = now.h; minM = now.mi; }
  if (tNow > tMax) { tMax = tNow; maxH = now.h; maxM = now.mi; }
  if (tNow >= HOT_C) {
    digitalWrite(LED_PIN, HIGH);
    ledcWriteTone(BUZZ_PIN, 2000);
  } else {
    digitalWrite(LED_PIN, LOW);
    ledcWriteTone(BUZZ_PIN, 0);
  }
}

void setup() {
  Serial.begin(115200);
  pinMode(BTN_PIN, INPUT_PULLUP);
  pinMode(LED_PIN, OUTPUT);
  ledcAttach(BUZZ_PIN, 2000, 8);
  ledcWriteTone(BUZZ_PIN, 0);

  Wire.begin(SDA_PIN, SCL_PIN);
  if (!bme.begin(0x77)) Serial.println("BME280 not found");
  if (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) Serial.println("OLED not found");

  if (digitalRead(BTN_PIN) == LOW) {   // button held at boot: set the clock
    writeRtc(compileTime());
    Serial.println("Clock set to compile time");
  }
  readRtc(now);
}

void loop() {
  readRtc(now);
  unsigned long t = millis();
  if (t - lastSample >= SAMPLE_MS || lastSample == 0) {
    lastSample = t;
    sample();
  }

  bool b = digitalRead(BTN_PIN);
  if (lastBtn == HIGH && b == LOW) {   // press: next page
    page = (page + 1) % 3;
    delay(30);
  }
  lastBtn = b;

  drawPage();
  Serial.printf("%04d-%02d-%02d %02d:%02d:%02d  %.2f C  min %.2f max %.2f\n",
                now.y, now.mo, now.d, now.h, now.mi, now.s, tNow, tMin, tMax);
  delay(200);
}
