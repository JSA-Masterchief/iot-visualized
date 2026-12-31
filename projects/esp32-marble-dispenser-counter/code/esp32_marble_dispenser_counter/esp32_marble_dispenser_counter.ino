// Bead dispenser with a drop counter, ESP32 DevKitC.
// Wiring: photo interrupter VCC -> 3V3, GND -> GND, D -> GPIO27
//         servo gate brown -> GND, red -> 5V, orange -> GPIO26 (50 Hz PWM via LEDC)
//         start button one leg -> GPIO32, other leg -> GND (INPUT_PULLUP, press reads LOW)
//         OLED (I2C, 0x3C) VCC -> 3V3, GND -> GND, SDA -> GPIO21, SCL -> GPIO22
//         passive buzzer + -> GPIO25, - -> GND

#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const int SLOT_PIN = 27;
const int BLOCKED_LEVEL = LOW;          // the slot's output while a bead is in the beam (check it)
const int GATE_PIN = 26;
const int START_PIN = 32;
const int CHIME_PIN = 25;

const int TARGET = 10;                  // beads per batch
const int GATE_OPEN_DEG = 90;
const int GATE_SHUT_DEG = 0;
const unsigned long JAM_MS = 10000UL;   // no bead for this long while open: jam
const unsigned long BEAD_GAP_MS = 60UL; // ignore a second break this soon after the first
const unsigned long DEBOUNCE_MS = 30;
const unsigned long DRAW_EVERY_MS = 200;

enum DispenserState { DISP_READY, DISP_RUNNING, DISP_DONE, DISP_JAM };
DispenserState state = DISP_READY;

Adafruit_SSD1306 display(128, 64, &Wire, -1);
int count = 0;
unsigned long lastBead = 0;
unsigned long lastBreak = 0;
int lastSlot = HIGH;
unsigned long lastDraw = 0;

bool lastRaw = false;
bool stable = false;
unsigned long changedAt = 0;

// Servo pulse width in microseconds to a 16-bit LEDC duty for a 50 Hz signal.
uint32_t pulseToDuty(uint32_t us) {
  return (uint32_t)((uint64_t)us * ((1UL << 16) - 1) / 20000UL);
}

void setGate(int degrees) {
  long us = map(degrees, 0, 180, 500, 2400);
  ledcWrite(GATE_PIN, pulseToDuty((uint32_t)us));
}

// True on the press edge of the start button, after a debounce.
bool startPressed(unsigned long now) {
  bool raw = (digitalRead(START_PIN) == LOW);
  if (raw != lastRaw) {
    lastRaw = raw;
    changedAt = now;
  }
  if (now - changedAt >= DEBOUNCE_MS && raw != stable) {
    stable = raw;
    return raw;
  }
  return false;
}

void beep(unsigned int hz, unsigned long ms) {
  tone(CHIME_PIN, hz, ms);
}

void drawScreen() {
  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(1);
  display.setCursor(0, 0);
  display.print("Bead dispenser");

  display.setTextSize(3);
  display.setCursor(0, 16);
  display.print(count);
  display.print("/");
  display.print(TARGET);

  display.setTextSize(1);
  display.setCursor(0, 52);
  switch (state) {
    case DISP_READY:   display.print("Ready. Press start"); break;
    case DISP_RUNNING: display.print("Dispensing..."); break;
    case DISP_DONE:    display.print("Batch done!"); break;
    case DISP_JAM:     display.print("JAM: clear outlet"); break;
  }
  display.display();
}

void setup() {
  pinMode(SLOT_PIN, INPUT);
  pinMode(START_PIN, INPUT_PULLUP);
  pinMode(CHIME_PIN, OUTPUT);
  ledcAttach(GATE_PIN, 50, 16);           // 50 Hz, 16-bit duty
  setGate(GATE_SHUT_DEG);
  Serial.begin(115200);
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  drawScreen();
}

void loop() {
  unsigned long now = millis();

  if (startPressed(now)) {
    if (state == DISP_RUNNING) {
      setGate(GATE_SHUT_DEG);
      state = DISP_READY;
      count = 0;
    } else {
      count = 0;
      state = DISP_RUNNING;
      lastBead = now;
      setGate(GATE_OPEN_DEG);
      beep(1200, 80);
    }
    Serial.println(state == DISP_RUNNING ? "batch started" : "batch cancelled");
  }

  if (state == DISP_RUNNING) {
    // A bead breaks the beam: the level changes to BLOCKED_LEVEL.
    int slot = digitalRead(SLOT_PIN);
    if (slot == BLOCKED_LEVEL && lastSlot != BLOCKED_LEVEL && now - lastBreak >= BEAD_GAP_MS) {
      lastBreak = now;
      count++;
      lastBead = now;
      Serial.print("bead ");
      Serial.println(count);
    }
    lastSlot = slot;

    if (count >= TARGET) {
      setGate(GATE_SHUT_DEG);
      state = DISP_DONE;
      beep(2000, 300);
      delay(350);
      beep(2600, 400);
    } else if (now - lastBead >= JAM_MS) {
      setGate(GATE_SHUT_DEG);
      state = DISP_JAM;
      beep(400, 500);
    }
  }

  if (now - lastDraw >= DRAW_EVERY_MS) {
    lastDraw = now;
    drawScreen();
  }
}
