// Coop door: opens at dawn, closes at dusk, with a button to override by hand.
// Wiring: light sensor VCC -> 5V, GND -> GND_1, SIG -> A0
//         servo brown -> GND_2, red -> 5V, orange -> D9
//         override button one leg -> D2, diagonal leg -> GND_2 (INPUT_PULLUP, press reads LOW)
//         indicator LED anode through 220 Ohm -> D8, cathode -> GND_2 (on while the door is open)

#include <Servo.h>

const int LIGHT_PIN = A0;
const int DOOR_PIN = 9;
const int OVERRIDE_PIN = 2;
const int LAMP_PIN = 8;

// Light readings from your sensor. Set these from the numbers you see in daylight and in the dark.
// The gap between them is the hysteresis: between the two, the door keeps its last state.
const int DAY_LEVEL = 600;
const int NIGHT_LEVEL = 400;

const int OPEN_ANGLE = 90;
const int CLOSED_ANGLE = 0;
const int SAMPLES = 8;                        // readings averaged for each check
const unsigned long CHECK_EVERY_MS = 1000;
const unsigned long PRINT_EVERY_MS = 2000;
const unsigned long DEBOUNCE_MS = 30;

Servo door;
bool doorOpen = false;
bool dayMode = false;
bool manual = false;                          // true after a button press, until dawn or dusk

unsigned long lastCheck = 0;
unsigned long lastPrint = 0;
bool lastRaw = false;
bool stable = false;
unsigned long changedAt = 0;

int averagedLight() {
  long total = 0;
  for (int i = 0; i < SAMPLES; i++) {
    total += analogRead(LIGHT_PIN);
    delay(2);
  }
  return (int)(total / SAMPLES);
}

void moveDoor(bool open) {
  doorOpen = open;
  door.write(open ? OPEN_ANGLE : CLOSED_ANGLE);
  digitalWrite(LAMP_PIN, open ? HIGH : LOW);
}

// True on the press edge of the override button, after a debounce.
bool overridePressed() {
  bool raw = (digitalRead(OVERRIDE_PIN) == LOW);
  unsigned long now = millis();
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

void setup() {
  pinMode(OVERRIDE_PIN, INPUT_PULLUP);
  pinMode(LAMP_PIN, OUTPUT);
  door.attach(DOOR_PIN);
  Serial.begin(9600);

  int level = averagedLight();
  dayMode = (level >= DAY_LEVEL);
  moveDoor(dayMode);
}

void loop() {
  unsigned long now = millis();

  if (overridePressed()) {
    manual = true;
    moveDoor(!doorOpen);
    Serial.println("override: door moved by hand");
  }

  if (now - lastCheck >= CHECK_EVERY_MS) {
    lastCheck = now;
    int level = averagedLight();

    // Dawn: the light rises above DAY_LEVEL. Dusk: it falls below NIGHT_LEVEL.
    if (!dayMode && level >= DAY_LEVEL) {
      dayMode = true;
      manual = false;
      moveDoor(true);
      Serial.println("dawn: door opens");
    } else if (dayMode && level <= NIGHT_LEVEL) {
      dayMode = false;
      manual = false;
      moveDoor(false);
      Serial.println("dusk: door closes");
    }

    if (now - lastPrint >= PRINT_EVERY_MS) {
      lastPrint = now;
      Serial.print("light ");
      Serial.print(level);
      Serial.print(dayMode ? "  day" : "  night");
      Serial.print(doorOpen ? "  door open" : "  door closed");
      Serial.println(manual ? "  (manual)" : "");
    }
  }
}
