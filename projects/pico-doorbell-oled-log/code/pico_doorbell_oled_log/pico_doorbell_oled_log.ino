// Doorbell with a visit log, do-not-disturb and an OLED.
// Wiring: bell button one leg -> GP14, diagonal leg -> GND_13 (INPUT_PULLUP, press reads LOW)
//         passive buzzer + -> GP15, - -> GND_18
//         LED anode through 220 Ohm -> GP13, cathode -> GND_23
//         OLED (I2C, 0x3C) VCC -> 3V3, GND -> GND_3, SDA -> GP4, SCL -> GP5

#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const int BELL_PIN = 14;
const int CHIME_PIN = 15;
const int LAMP_PIN = 13;
const int LOG_SIZE = 6;                       // the last six visits are kept
const unsigned long HOLD_MS = 1500;           // a press this long toggles do-not-disturb
const unsigned long DEBOUNCE_MS = 30;
const unsigned long LAMP_MS = 2000;
const unsigned long LIST_EVERY_MS = 4000;     // switch between the home and log screens
const unsigned long DRAW_EVERY_MS = 250;

Adafruit_SSD1306 display(128, 64, &Wire, -1);

unsigned long visitTimes[LOG_SIZE];
int visitTotal = 0;                           // every visit, not just the ones in the log
bool doNotDisturb = false;
unsigned long lampUntil = 0;
bool showingLog = false;
unsigned long lastSwitch = 0;
unsigned long lastDraw = 0;

bool lastRaw = false;
bool stable = false;
unsigned long changedAt = 0;
unsigned long pressedAt = 0;
bool holdFired = false;

// Returns 1 for a short press (on release), 2 for a hold of HOLD_MS (once).
int bellEvent(unsigned long now) {
  bool raw = (digitalRead(BELL_PIN) == LOW);
  if (raw != lastRaw) {
    lastRaw = raw;
    changedAt = now;
  }
  if (now - changedAt >= DEBOUNCE_MS && raw != stable) {
    stable = raw;
    if (stable) {
      pressedAt = now;
      holdFired = false;
    } else if (!holdFired) {
      return 1;
    }
  }
  if (stable && !holdFired && now - pressedAt >= HOLD_MS) {
    holdFired = true;
    return 2;
  }
  return 0;
}

// Print milliseconds since power-up as hh:mm:ss.
void printUptime(unsigned long ms) {
  unsigned long secs = ms / 1000;
  unsigned long hours = secs / 3600;
  unsigned long mins = (secs / 60) % 60;
  unsigned long s = secs % 60;
  if (hours < 10) display.print("0");
  display.print(hours);
  display.print(":");
  if (mins < 10) display.print("0");
  display.print(mins);
  display.print(":");
  if (s < 10) display.print("0");
  display.print(s);
}

void recordVisit(unsigned long now) {
  visitTimes[visitTotal % LOG_SIZE] = now;
  visitTotal++;
  lampUntil = now + LAMP_MS;
  if (!doNotDisturb) {
    tone(CHIME_PIN, 1319, 220);
    delay(240);
    tone(CHIME_PIN, 988, 300);
  }
}

void drawHome(unsigned long now) {
  display.setTextSize(2);
  display.setCursor(0, 0);
  display.print("Doorbell");
  display.setTextSize(1);
  display.setCursor(0, 24);
  display.print("Do not disturb: ");
  display.print(doNotDisturb ? "ON" : "off");
  display.setCursor(0, 36);
  display.print("Visits: ");
  display.print(visitTotal);
  display.setCursor(0, 50);
  if (visitTotal > 0) {
    display.print("Last at ");
    printUptime(visitTimes[(visitTotal - 1) % LOG_SIZE]);
  } else {
    display.print("Nobody yet");
  }
  (void)now;
}

void drawLog() {
  display.setTextSize(1);
  display.setCursor(0, 0);
  display.print("Recent visits (up time)");
  int shown = visitTotal < LOG_SIZE ? visitTotal : LOG_SIZE;
  for (int i = 0; i < shown; i++) {
    int index = (visitTotal - 1 - i) % LOG_SIZE;
    display.setCursor(0, 14 + i * 9);
    display.print(i + 1);
    display.print(". ");
    printUptime(visitTimes[index]);
  }
  if (shown == 0) {
    display.setCursor(0, 20);
    display.print("No visits yet");
  }
}

void setup() {
  pinMode(BELL_PIN, INPUT_PULLUP);
  pinMode(CHIME_PIN, OUTPUT);
  pinMode(LAMP_PIN, OUTPUT);
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  display.clearDisplay();
  display.display();
}

void loop() {
  unsigned long now = millis();

  int event = bellEvent(now);
  if (event == 1) {
    recordVisit(now);
  } else if (event == 2) {
    doNotDisturb = !doNotDisturb;
    tone(CHIME_PIN, doNotDisturb ? 660 : 880, 120);
  }

  digitalWrite(LAMP_PIN, now < lampUntil ? HIGH : LOW);

  if (now - lastSwitch >= LIST_EVERY_MS) {
    lastSwitch = now;
    showingLog = !showingLog;
  }

  if (now - lastDraw >= DRAW_EVERY_MS) {
    lastDraw = now;
    display.clearDisplay();
    display.setTextColor(SSD1306_WHITE);
    if (showingLog) {
      drawLog();
    } else {
      drawHome(now);
    }
    display.display();
  }
}
