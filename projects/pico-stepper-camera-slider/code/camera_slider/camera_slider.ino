// Camera slider on the Pico. A4988 driver: STEP GP10, DIR GP11, EN and RST/SLP tied.
// EC11 encoder on GP12 (A) and GP13 (B) sets the speed. Button on GP14 starts and
// stops the run. A shutter LED on GP15 flashes every STEPS_PER_SHOT steps.
#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const int STEP_PIN = 10;
const int DIR_PIN = 11;
const int ENC_A = 12;
const int ENC_B = 13;
const int GO_PIN = 14;
const int SHUTTER_PIN = 15;
const int MIN_SPS = 20;          // steps per second, slowest
const int MAX_SPS = 800;         // fastest
const int STEPS_PER_SHOT = 200;

Adafruit_SSD1306 display(128, 32, &Wire, -1);

int sps = 120;                   // current speed in steps per second
bool running = false;
bool forward = true;
bool lastGo = HIGH;
long totalSteps = 0;
long shotSteps = 0;
unsigned long lastStep = 0;
unsigned long shutterUntil = 0;

// Quadrature decoding by state table: each (old, new) pair gives +1, -1 or 0.
int8_t encTable[16] = {0, -1, 1, 0, 1, 0, 0, -1, -1, 0, 0, 1, 0, 1, -1, 0};
uint8_t encState = 0;

void readEncoder() {
  uint8_t a = digitalRead(ENC_A);
  uint8_t b = digitalRead(ENC_B);
  uint8_t now = (a << 1) | b;
  int8_t d = encTable[(encState << 2) | now];
  encState = now;
  if (d != 0) {
    sps += d * 10;
    sps = constrain(sps, MIN_SPS, MAX_SPS);
  }
}

void drawScreen() {
  display.clearDisplay();
  display.setTextSize(1);
  display.setTextColor(SSD1306_WHITE);
  display.setCursor(0, 0);
  display.print(running ? "RUN " : "STOP ");
  display.print(forward ? "fwd " : "rev ");
  display.print(sps);
  display.print(" sps");
  display.setCursor(0, 14);
  display.print("Steps ");
  display.print(totalSteps);
  display.setCursor(0, 24);
  display.print("Shot in ");
  display.print(STEPS_PER_SHOT - shotSteps);
  display.display();
}

void setup() {
  pinMode(STEP_PIN, OUTPUT);
  pinMode(DIR_PIN, OUTPUT);
  pinMode(ENC_A, INPUT_PULLUP);
  pinMode(ENC_B, INPUT_PULLUP);
  pinMode(GO_PIN, INPUT_PULLUP);
  pinMode(SHUTTER_PIN, OUTPUT);
  digitalWrite(STEP_PIN, LOW);
  digitalWrite(DIR_PIN, forward ? HIGH : LOW);

  Wire.setSDA(4);
  Wire.setSCL(5);
  Wire.begin();
  if (!display.begin(SSD1306_SWITCHCAPVCC, 0x3C)) {
    while (true) delay(1000);
  }
  encState = (digitalRead(ENC_A) << 1) | digitalRead(ENC_B);
}

void loop() {
  readEncoder();

  bool g = digitalRead(GO_PIN);
  if (lastGo == HIGH && g == LOW) {
    running = !running;
    delay(30);
  }
  lastGo = g;

  if (running) {
    unsigned long interval = 1000000UL / sps;
    if (micros() - lastStep >= interval) {
      lastStep = micros();
      digitalWrite(STEP_PIN, HIGH);
      delayMicroseconds(3);            // A4988 needs at least 1 us high
      digitalWrite(STEP_PIN, LOW);
      totalSteps++;
      shotSteps++;
      if (shotSteps >= STEPS_PER_SHOT) {
        shotSteps = 0;
        shutterUntil = millis() + 120;
      }
    }
  }

  digitalWrite(SHUTTER_PIN, millis() < shutterUntil ? HIGH : LOW);
  drawScreen();
  delay(10);
}
