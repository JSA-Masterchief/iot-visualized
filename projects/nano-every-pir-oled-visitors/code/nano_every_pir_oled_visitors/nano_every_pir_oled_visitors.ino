// Visitor counter: an HC-SR501 on D2 counts rising edges of motion. The OLED on A4/A5 shows the
// count and seconds since the last visitor. The LED on D3 is on while motion is seen.
// The sensor needs about a minute to settle after power-up.
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const byte PIR_PIN = 2;
const byte LED_PIN = 3;
const byte OLED_ADDR = 0x3C;
const unsigned long WARM_UP_MS = 60000UL;
const unsigned long HOLD_MS = 4000UL;      // one visit is counted once per this window

Adafruit_SSD1306 display(128, 32, &Wire, -1);
unsigned long visitors = 0;
unsigned long lastVisit = 0;
unsigned long lastMotion = 0;
int lastPir = LOW;

void draw(bool warming) {
  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(1);
  display.setCursor(0, 0);
  if (warming) {
    display.print("Warming up...");
  } else {
    display.setTextSize(2);
    display.print("Visitors ");
    display.print(visitors);
    display.setTextSize(1);
    display.setCursor(0, 24);
    if (lastVisit == 0) {
      display.print("None yet");
    } else {
      display.print("Last ");
      display.print((millis() - lastVisit) / 1000);
      display.print(" s ago");
    }
  }
  display.display();
}

void setup() {
  pinMode(PIR_PIN, INPUT);
  pinMode(LED_PIN, OUTPUT);
  if (!display.begin(SSD1306_SWITCHCAPVCC, OLED_ADDR)) {
    while (true) delay(100);
  }
  draw(true);
}

void loop() {
  bool warming = millis() < WARM_UP_MS;
  int pir = digitalRead(PIR_PIN);
  digitalWrite(LED_PIN, pir);

  if (!warming && lastPir == LOW && pir == HIGH) {
    if (lastMotion == 0 || millis() - lastMotion > HOLD_MS) {
      visitors++;
      lastVisit = millis();
    }
    lastMotion = millis();
  }
  lastPir = pir;

  draw(warming);
  delay(200);
}
