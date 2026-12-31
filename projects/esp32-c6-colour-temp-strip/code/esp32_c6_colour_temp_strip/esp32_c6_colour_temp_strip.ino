// Temperature colour strip on an ESP32-C6.
// DHT22 on GPIO6, WS2812 pixel on GPIO7, unit button GPIO1 to GND, buzzer GPIO10,
// OLED on I2C (SDA GPIO22, SCL GPIO23).
#include <Wire.h>
#include <DHT.h>
#include <Adafruit_NeoPixel.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const int DHT_PIN = 6;
const int PIXEL_PIN = 7;
const int BUTTON_PIN = 1;
const int BUZZ_PIN = 10;
const int SDA_PIN = 22;
const int SCL_PIN = 23;
const float ALARM_FEELS_C = 32.0;

DHT dht(DHT_PIN, DHT22);
Adafruit_NeoPixel pixel(1, PIXEL_PIN, NEO_GRB + NEO_KHZ800);
Adafruit_SSD1306 display(128, 32, &Wire, -1);

bool useFahrenheit = false;
bool lastButton = HIGH;
unsigned long pressedAt = 0;
float tMin = 1000, tMax = -1000;
unsigned long lastBeep = 0;

// Colour ramp: blue (cold) to green, amber and red (hot). Input in Celsius.
uint32_t colourFor(float c) {
  if (c < 18) return pixel.Color(0, 40, 255);
  if (c < 22) return pixel.Color(0, 200, 80);
  if (c < 26) return pixel.Color(255, 140, 0);
  return pixel.Color(255, 0, 0);
}

float shown(float c) { return useFahrenheit ? c * 9.0 / 5.0 + 32.0 : c; }
const char *unitText() { return useFahrenheit ? "F" : "C"; }

void handleButton() {
  bool button = digitalRead(BUTTON_PIN);
  if (lastButton == HIGH && button == LOW) pressedAt = millis();
  if (lastButton == LOW && button == HIGH) {
    unsigned long held = millis() - pressedAt;
    if (held > 1500) {                     // long press: clear min and max
      tMin = 1000;
      tMax = -1000;
    } else if (held > 30) {                // short press: switch the unit
      useFahrenheit = !useFahrenheit;
    }
  }
  lastButton = button;
}

void setup() {
  Serial.begin(115200);
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  pinMode(BUZZ_PIN, OUTPUT);
  pixel.begin();
  pixel.setBrightness(60);
  pixel.show();
  dht.begin();
  Wire.begin(SDA_PIN, SCL_PIN);
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  display.setTextColor(SSD1306_WHITE);
  delay(2000);                             // the DHT22 needs about 2 s after power-up
}

void loop() {
  handleButton();
  float t = dht.readTemperature();
  float h = dht.readHumidity();
  if (isnan(t) || isnan(h)) {
    display.clearDisplay();
    display.setCursor(0, 8);
    display.print("sensor not reading");
    display.display();
    delay(2000);
    return;
  }
  float feels = dht.computeHeatIndex(t, h, false);
  if (t < tMin) tMin = t;
  if (t > tMax) tMax = t;

  pixel.setPixelColor(0, colourFor(t));
  pixel.show();

  display.clearDisplay();
  display.setCursor(0, 0);
  display.print(shown(t), 1); display.print(unitText());
  display.print("  H "); display.print(h, 0); display.print("%");
  display.setCursor(0, 12);
  display.print("min "); display.print(shown(tMin), 1);
  display.print("  max "); display.print(shown(tMax), 1);
  display.setCursor(0, 24);
  display.print("feels "); display.print(shown(feels), 1); display.print(unitText());
  display.display();

  if (feels >= ALARM_FEELS_C && millis() - lastBeep > 2000) {
    tone(BUZZ_PIN, 2400, 300);
    lastBeep = millis();
  }
  Serial.print(t, 1); Serial.print(" C  ");
  Serial.print(h, 0); Serial.print(" %  feels ");
  Serial.println(feels, 1);
  delay(2000);
}
