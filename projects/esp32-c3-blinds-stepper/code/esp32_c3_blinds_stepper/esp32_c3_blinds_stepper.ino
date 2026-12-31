// Motorised blind on an ESP32-C3: 28BYJ-48 through a ULN2003 on GPIO4-7, up button GPIO0, down button GPIO1,
// reed switch GPIO3 (zero point), status LED GPIO10.
const int IN_PINS[4] = {4, 5, 6, 7};
const int UP_PIN = 0;
const int DOWN_PIN = 1;
const int REED_PIN = 3;
const int LED_PIN = 10;
const long TOP_STEPS = 12000;     // half steps from the bottom rail to fully open
const int STEP_US = 1800;         // time per half step: a bigger number is slower and quieter

// Half-step pattern for the 28BYJ-48: one row per step, one column per coil.
const uint8_t SEQ[8][4] = {
  {1, 0, 0, 0}, {1, 1, 0, 0}, {0, 1, 0, 0}, {0, 1, 1, 0},
  {0, 0, 1, 0}, {0, 0, 1, 1}, {0, 0, 0, 1}, {1, 0, 0, 1}
};

long position = TOP_STEPS / 2;    // unknown until the reed switch sets zero
int phase = 0;
bool zeroed = false;

void releaseCoils() {
  for (int i = 0; i < 4; i++) digitalWrite(IN_PINS[i], LOW);
}

void stepOnce(int dir) {          // dir +1 winds up, -1 winds down
  phase = (phase + dir + 8) % 8;
  for (int i = 0; i < 4; i++) digitalWrite(IN_PINS[i], SEQ[phase][i]);
  position += dir;
  delayMicroseconds(STEP_US);
}

void setup() {
  Serial.begin(115200);
  for (int i = 0; i < 4; i++) pinMode(IN_PINS[i], OUTPUT);
  pinMode(UP_PIN, INPUT_PULLUP);
  pinMode(DOWN_PIN, INPUT_PULLUP);
  pinMode(REED_PIN, INPUT_PULLUP);
  pinMode(LED_PIN, OUTPUT);
  releaseCoils();
}

void loop() {
  bool up = digitalRead(UP_PIN) == LOW;
  bool down = digitalRead(DOWN_PIN) == LOW;
  bool atZero = digitalRead(REED_PIN) == LOW;

  if (atZero && !zeroed) {        // magnet found: this is the bottom rail
    position = 0;
    zeroed = true;
    Serial.println("zero point set");
  }

  if (up && position < TOP_STEPS) {
    digitalWrite(LED_PIN, HIGH);
    stepOnce(+1);
  } else if (down && !(zeroed && position <= 0)) {
    digitalWrite(LED_PIN, HIGH);
    stepOnce(-1);
  } else {
    releaseCoils();
    digitalWrite(LED_PIN, LOW);
    delay(10);
  }

  static unsigned long lastPrint = 0;
  if (millis() - lastPrint > 1000) {
    lastPrint = millis();
    Serial.print("position "); Serial.print(position);
    Serial.print(zeroed ? " (zeroed)" : " (not zeroed yet)");
    Serial.println();
  }
}
