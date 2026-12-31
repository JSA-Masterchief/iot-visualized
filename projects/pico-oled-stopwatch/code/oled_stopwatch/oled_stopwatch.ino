// OLED stopwatch on the Pico. START button on GP14 starts and stops the clock.
// LAP button on GP15 stores a lap while running, and resets while stopped.
// OLED 128x32 on I2C0 (SDA GP4, SCL GP5).
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const int START_PIN = 14;
const int LAP_PIN = 15;
Adafruit_SSD1306 display(128, 32, &Wire, -1);

bool running = false;
unsigned long startedAt = 0;
unsigned long elapsedBefore = 0;   // time banked before the last stop
unsigned long lastLap = 0;
unsigned long lapTotal = 0;
bool lastStart = HIGH, lastLapBtn = HIGH;

unsigned long now() {
  return running ? elapsedBefore + (millis() - startedAt) : elapsedBefore;
}

void printTime(unsigned long ms) {
  unsigned long tenths = ms / 100;
  display.print(tenths / 600);            // minutes
  display.print(':');
  unsigned long secs = (tenths / 10) % 60;
  if (secs < 10) display.print('0');
  display.print(secs);
  display.print('.');
  display.print(tenths % 10);
}

void draw() {
  display.clearDisplay();
  display.setTextSize(2);
  display.setTextColor(SSD1306_WHITE);
  display.setCursor(0, 0);
  printTime(now());
  display.setTextSize(1);
  display.setCursor(0, 22);
  if (lapTotal > 0) {
    display.print("Lap ");
    printTime(lastLap);
  } else {
    display.print(running ? "running - LAP marks" : "stopped - LAP resets");
  }
  display.display();
}

void setup() {
  pinMode(START_PIN, INPUT_PULLUP);
  pinMode(LAP_PIN, INPUT_PULLUP);
  Serial.begin(115200);
  Wire.setSDA(4);
  Wire.setSCL(5);
  Wire.begin();
  if (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
    while (true) delay(1000);
  }
  draw();
}

void loop() {
  bool s = digitalRead(START_PIN);
  bool l = digitalRead(LAP_PIN);

  if (lastStart == HIGH && s == LOW) {
    if (running) {
      elapsedBefore = now();
      running = false;
    } else {
      startedAt = millis();
      running = true;
    }
    delay(30);
  }

  if (lastLapBtn == HIGH && l == LOW) {
    if (running) {
      unsigned long t = now();
      lastLap = t - lapTotal;      // time since the previous lap
      lapTotal = t;
    } else {
      elapsedBefore = 0;
      lapTotal = 0;
      lastLap = 0;
    }
    delay(30);
  }

  lastStart = s;
  lastLapBtn = l;
  draw();
  delay(50);
}
