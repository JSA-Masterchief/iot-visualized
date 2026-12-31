// Elevator floor simulator on a 4-digit 7-segment backpack (I2C).
// Wiring: backpack VCC -> 5V, GND -> GND_1, SDA -> A4, SCL -> A5 (Nano I2C pins)
//         up button one leg -> D2, down button one leg -> D3, diagonal legs -> GND_2 (INPUT_PULLUP)
//         door LED anode through 220 Ohm -> D8, cathode -> GND_2
//         passive buzzer (chime) + -> D9, - -> GND_2
// The left digit shows the target floor, the right digit the car's floor (dot on while moving).

#include <Wire.h>
#include <Adafruit_GFX.h>
#include <Adafruit_LEDBackpack.h>

const int UP_PIN = 2;
const int DOWN_PIN = 3;
const int DOOR_LED = 8;
const int CHIME_PIN = 9;
const int TOP_FLOOR = 3;                // floors 0 to 3
const unsigned long MOVE_MS = 1500;     // time to travel one floor
const unsigned long DOOR_MS = 2000;     // how long the doors stay open
const unsigned long DEBOUNCE_MS = 30;

Adafruit_7segment display;

enum CarState { CAR_IDLE, CAR_MOVING, CAR_DOORS };
CarState car = CAR_IDLE;
int floorNow = 0;
int floorTarget = 0;
unsigned long lastMove = 0;
unsigned long doorsAt = 0;

bool upLast = false;
bool upStable = false;
unsigned long upChanged = 0;
bool downLast = false;
bool downStable = false;
unsigned long downChanged = 0;

// True on the press edge of a button, after a debounce.
bool edge(int pin, bool &last, bool &stable, unsigned long &changed) {
  bool raw = (digitalRead(pin) == LOW);
  unsigned long now = millis();
  if (raw != last) {
    last = raw;
    changed = now;
  }
  if (now - changed >= DEBOUNCE_MS && raw != stable) {
    stable = raw;
    return raw;
  }
  return false;
}

void showFloors() {
  display.writeDigitNum(0, floorTarget, false);
  display.writeDigitRaw(1, 0);
  display.writeDigitRaw(3, 0);
  display.writeDigitNum(4, floorNow, car == CAR_MOVING);
  display.writeDisplay();
}

void playChime() {
  tone(CHIME_PIN, 1568, 150);
  delay(180);
  tone(CHIME_PIN, 1319, 250);
}

void setup() {
  pinMode(UP_PIN, INPUT_PULLUP);
  pinMode(DOWN_PIN, INPUT_PULLUP);
  pinMode(DOOR_LED, OUTPUT);
  pinMode(CHIME_PIN, OUTPUT);
  display.begin(0x70);
  display.setBrightness(6);
  showFloors();
}

void loop() {
  unsigned long now = millis();
  bool changed = false;

  if (edge(UP_PIN, upLast, upStable, upChanged) && upStable) {
    if (floorTarget < TOP_FLOOR) {
      floorTarget++;
    }
    changed = true;
  }
  if (edge(DOWN_PIN, downLast, downStable, downChanged) && downStable) {
    if (floorTarget > 0) {
      floorTarget--;
    }
    changed = true;
  }

  if (car == CAR_IDLE) {
    if (floorNow != floorTarget) {
      car = CAR_MOVING;
      lastMove = now;
      changed = true;
    }
  } else if (car == CAR_MOVING) {
    if (now - lastMove >= MOVE_MS) {
      lastMove = now;
      if (floorTarget != floorNow) {          // the target may have moved back to this floor
        floorNow += (floorTarget > floorNow) ? 1 : -1;
      }
      changed = true;
      if (floorNow == floorTarget) {
        car = CAR_DOORS;
        doorsAt = now;
        digitalWrite(DOOR_LED, HIGH);
        playChime();
      }
    }
  } else if (car == CAR_DOORS) {
    if (now - doorsAt >= DOOR_MS) {
      car = CAR_IDLE;
      digitalWrite(DOOR_LED, LOW);
      changed = true;
    }
  }

  if (changed) {
    showFloors();
  }
}
