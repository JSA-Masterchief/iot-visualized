// CO2 meter on a Pico 2. SCD41 on I2C0 (SDA GP4, SCL GP5), OLED on the same bus.
// NeoPixel data on GP2 drives an 8-pixel bar. Button on GP14 flips the screen.
// Buzzer on GP15 beeps above 1500 ppm.
#include <Wire.h>
#include <SensirionI2cScd4x.h>
#include <Adafruit_NeoPixel.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const int PIXEL_PIN = 2;
const int PIXELS = 8;
const int BUTTON_PIN = 14;
const int BUZZER_PIN = 15;
const uint16_t ALARM_PPM = 1500;

SensirionI2cScd4x scd4x;
Adafruit_NeoPixel bar(PIXELS, PIXEL_PIN, NEO_GRB + NEO_KHZ800);
Adafruit_SSD1306 display(128, 32, &Wire, -1);

uint16_t co2 = 0;
float tC = 0, rh = 0;
bool haveReading = false;
int page = 0;
bool lastButton = HIGH;
unsigned long lastRead = 0;

void drawBar() {
  // 400 ppm is fresh air, 2000 ppm is full scale.
  int lit = constrain(map(co2, 400, 2000, 0, PIXELS), 0, PIXELS);
  for (int i = 0; i < PIXELS; i++) {
    uint32_t c;
    if (i < lit) {
      float frac = (float)i / PIXELS;
      if (frac < 0.5) c = bar.Color(0, 60, 0);        // green
      else if (frac < 0.75) c = bar.Color(60, 50, 0); // yellow
      else c = bar.Color(70, 0, 0);                   // red
    } else {
      c = 0;
    }
    bar.setPixelColor(i, c);
  }
  bar.show();
}

void drawScreen() {
  display.clearDisplay();
  display.setTextSize(1);
  display.setTextColor(SSD1306_WHITE);
  display.setCursor(0, 0);
  if (!haveReading) {
    display.print("Warming up...");
  } else if (page == 0) {
    display.setTextSize(2);
    display.print(co2);
    display.setTextSize(1);
    display.print(" ppm");
    display.setCursor(0, 22);
    display.print(co2 > ALARM_PPM ? "OPEN A WINDOW" : "Air is fine");
  } else {
    display.print("Temp ");
    display.print(tC, 1);
    display.print(" C");
    display.setCursor(0, 16);
    display.print("Humidity ");
    display.print(rh, 0);
    display.print(" %");
  }
  display.display();
}

void setup() {
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  pinMode(BUZZER_PIN, OUTPUT);
  digitalWrite(BUZZER_PIN, LOW);
  bar.begin();
  bar.show();

  Serial.begin(115200);
  Wire.setSDA(4);
  Wire.setSCL(5);
  Wire.begin();
  if (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
    while (true) delay(1000);
  }
  scd4x.begin(Wire, 0x62);
  scd4x.stopPeriodicMeasurement();
  scd4x.startPeriodicMeasurement();   // one reading every 5 seconds
}

void loop() {
  bool b = digitalRead(BUTTON_PIN);
  if (lastButton == HIGH && b == LOW) {
    page = 1 - page;
    delay(30);
  }
  lastButton = b;

  if (millis() - lastRead >= 5000) {
    lastRead = millis();
    uint16_t c;
    float t, h;
    uint16_t err = scd4x.readMeasurement(c, t, h);
    if (err == 0 && c != 0) {
      co2 = c;
      tC = t;
      rh = h;
      haveReading = true;
      Serial.print("CO2 ");
      Serial.print(co2);
      Serial.println(" ppm");
    }
    digitalWrite(BUZZER_PIN, (haveReading && co2 > ALARM_PPM) ? HIGH : LOW);
  }

  if (haveReading) drawBar();
  drawScreen();
  delay(50);
}
