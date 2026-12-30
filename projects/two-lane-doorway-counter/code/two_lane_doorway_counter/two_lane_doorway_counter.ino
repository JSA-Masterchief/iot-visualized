// Two-lane doorway counter: two VL53L0X lasers on TCA9548A channels 0 and 1; the order they break gives the direction.
// Wiring: LCD RS D12, E D11, D4 D5, D5 D4, D6 D3, D7 D2, RW GND_2, VSS GND_1, VDD 5V, A 220 Ohm to 5V, K GND_3; contrast pot
//         TCA9548A VIN -> 5V, GND -> GND_1, SDA -> SDA, SCL -> SCL, A0-A2 -> GND_2 (address 0x70)
//         left VL53L0X VIN -> 5V, GND -> GND_1, SCL -> SC0, SDA -> SD0
//         right VL53L0X VIN -> 5V, GND -> GND_1, SCL -> SC1, SDA -> SD1
//         buzzer VCC -> 5V, GND -> GND_2, SIG -> D8
// Libraries: "Adafruit VL53L0X", "LiquidCrystal"

#include <Wire.h>
#include <Adafruit_VL53L0X.h>
#include <LiquidCrystal.h>
#include <string.h>

LiquidCrystal lcd(12, 11, 5, 4, 3, 2);   // RS, E, D4, D5, D6, D7
Adafruit_VL53L0X leftLaser;
Adafruit_VL53L0X rightLaser;
const uint8_t MUX_ADDRESS = 0x70;
const int ALARM_PIN = 8;
const int BEAM_MM = 800;                 // closer than this means a person is in the beam
const unsigned long WINDOW_MS = 1500;    // both beams must break within this time
const unsigned long CLEAR_MS = 300;      // both beams must be clear this long to re-arm

enum State { IDLE, LEFT_FIRST, RIGHT_FIRST, WAIT_CLEAR };
State state = IDLE;
unsigned long stateSince = 0;
long people = 0;
char lastDirection[8] = "none";

void selectChannel(uint8_t ch) {
  Wire.beginTransmission(MUX_ADDRESS);
  Wire.write(1 << ch);
  Wire.endTransmission();
}

uint16_t readLeft() {
  selectChannel(0);
  return leftLaser.readRange();
}

uint16_t readRight() {
  selectChannel(1);
  return rightLaser.readRange();
}

void beep() {
  digitalWrite(ALARM_PIN, HIGH);
  delay(80);
  digitalWrite(ALARM_PIN, LOW);
}

void setState(State s) {
  state = s;
  stateSince = millis();
}

void setup() {
  Serial.begin(9600);
  pinMode(ALARM_PIN, OUTPUT);
  Wire.begin();
  lcd.begin(16, 2);
  selectChannel(0);
  if (!leftLaser.begin(0x29, &Wire)) {
    lcd.print("left VL53L0X?");
    while (true) {}
  }
  selectChannel(1);
  if (!rightLaser.begin(0x29, &Wire)) {
    lcd.print("right VL53L0X?");
    while (true) {}
  }
  lcd.print("Doorway count");
  delay(800);
}

void loop() {
  bool leftBlocked = readLeft() < BEAM_MM;
  bool rightBlocked = readRight() < BEAM_MM;
  unsigned long elapsed = millis() - stateSince;

  switch (state) {
    case IDLE:
      if (leftBlocked && !rightBlocked) setState(LEFT_FIRST);
      else if (rightBlocked && !leftBlocked) setState(RIGHT_FIRST);
      break;
    case LEFT_FIRST:
      if (rightBlocked) {                // the right beam broke second: a person came IN
        people++;
        strcpy(lastDirection, "in");
        beep();
        setState(WAIT_CLEAR);
      } else if (elapsed > WINDOW_MS || !leftBlocked) {
        setState(IDLE);
      }
      break;
    case RIGHT_FIRST:
      if (leftBlocked) {                 // the left beam broke second: a person went OUT
        if (people > 0) people--;
        strcpy(lastDirection, "out");
        beep();
        setState(WAIT_CLEAR);
      } else if (elapsed > WINDOW_MS || !rightBlocked) {
        setState(IDLE);
      }
      break;
    case WAIT_CLEAR:
      if (!leftBlocked && !rightBlocked) {
        if (elapsed > CLEAR_MS) setState(IDLE);
      } else {
        stateSince = millis();
      }
      break;
  }

  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("people in: ");
  lcd.print(people);
  lcd.setCursor(0, 1);
  lcd.print("last: ");
  lcd.print(lastDirection);
  Serial.print("L ");
  Serial.print(leftBlocked);
  Serial.print(" R ");
  Serial.print(rightBlocked);
  Serial.print(" people ");
  Serial.println(people);
  delay(50);
}
