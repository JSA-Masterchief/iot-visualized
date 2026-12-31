// Tank robot: DRV8835 in IN/IN mode, two gearmotors, KY-023 joystick, two bump switches, buzzer.
// Wiring: left motor AIN1 D5 / AIN2 D6, right motor BIN1 D9 / BIN2 D10,
// joystick VRx A0, VRy A1, SW D2, bump left D4, bump right D7, buzzer D12.

const int L_FWD = 5;     // AIN1
const int L_REV = 6;     // AIN2
const int R_FWD = 9;     // BIN1
const int R_REV = 10;    // BIN2
const int PIN_VRX = A0;
const int PIN_VRY = A1;
const int PIN_STICK_BTN = 2;
const int PIN_BUMP_L = 4;
const int PIN_BUMP_R = 7;
const int PIN_BUZZ = 12;

const int MAX_PWM = 160;          // about 6 V from the 9 V battery
const int DEADZONE = 60;

int centreX = 512;
int centreY = 512;

bool autoMode = false;
bool lastStick = LOW;
unsigned long lastStickMs = 0;

enum Mode { FORWARD, BACK, TURN };
Mode state = FORWARD;
unsigned long stateStart = 0;
bool turnLeft = true;

// speed from -MAX_PWM to +MAX_PWM. Positive drives the motor forward.
void setMotor(int fwdPin, int revPin, int speed) {
  speed = constrain(speed, -MAX_PWM, MAX_PWM);
  if (speed >= 0) {
    analogWrite(fwdPin, speed);
    analogWrite(revPin, 0);
  } else {
    analogWrite(fwdPin, 0);
    analogWrite(revPin, -speed);
  }
}

void drive(int left, int right) {
  setMotor(L_FWD, L_REV, left);
  setMotor(R_FWD, R_REV, right);
}

void beep(int ms) {
  digitalWrite(PIN_BUZZ, HIGH);
  delay(ms);
  digitalWrite(PIN_BUZZ, LOW);
}

void calibrateStick() {
  long sx = 0, sy = 0;
  for (int i = 0; i < 40; i++) {
    sx += analogRead(PIN_VRX);
    sy += analogRead(PIN_VRY);
    delay(20);
  }
  centreX = sx / 40;
  centreY = sy / 40;
  Serial.print("centre x="); Serial.print(centreX);
  Serial.print(" y="); Serial.println(centreY);
}

int axis(int raw, int centre) {
  int d = raw - centre;
  if (abs(d) < DEADZONE) return 0;
  return map(d, d > 0 ? DEADZONE : -DEADZONE, d > 0 ? 512 : -512, 0, d > 0 ? MAX_PWM : -MAX_PWM);
}

void setup() {
  pinMode(L_FWD, OUTPUT);
  pinMode(L_REV, OUTPUT);
  pinMode(R_FWD, OUTPUT);
  pinMode(R_REV, OUTPUT);
  pinMode(PIN_STICK_BTN, INPUT);
  pinMode(PIN_BUMP_L, INPUT_PULLUP);
  pinMode(PIN_BUMP_R, INPUT_PULLUP);
  pinMode(PIN_BUZZ, OUTPUT);
  digitalWrite(PIN_BUZZ, LOW);
  Serial.begin(9600);
  delay(500);
  calibrateStick();
  drive(0, 0);
  Serial.println("manual mode. Press the stick to start auto mode.");
}

void checkStickButton() {
  bool now = digitalRead(PIN_STICK_BTN);          // KY-023 SW goes HIGH when pressed
  if (now == HIGH && lastStick == LOW && millis() - lastStickMs > 300) {
    autoMode = !autoMode;
    lastStickMs = millis();
    state = FORWARD;
    stateStart = millis();
    Serial.println(autoMode ? "auto mode" : "manual mode");
  }
  lastStick = now;
}

void manualDrive() {
  // Forward is the sign flip of the Y axis. If the robot backs up when you push away from you, swap the signs here.
  int fwd = -axis(analogRead(PIN_VRY), centreY);
  int x = axis(analogRead(PIN_VRX), centreX);
  int left = fwd + x;
  int right = fwd - x;
  drive(constrain(left, -MAX_PWM, MAX_PWM), constrain(right, -MAX_PWM, MAX_PWM));
}

void autoDrive() {
  unsigned long now = millis();
  bool bumpL = digitalRead(PIN_BUMP_L) == LOW;     // bump switches are active LOW
  bool bumpR = digitalRead(PIN_BUMP_R) == LOW;

  if (state == FORWARD) {
    drive(MAX_PWM, MAX_PWM);
    if (bumpL || bumpR) {
      turnLeft = !bumpL;                         // turn away from the side that was hit
      beep(120);
      state = BACK;
      stateStart = now;
    }
  } else if (state == BACK) {
    drive(-MAX_PWM, -MAX_PWM);
    if (now - stateStart > 600) {
      state = TURN;
      stateStart = now;
    }
  } else if (state == TURN) {
    if (turnLeft) drive(-MAX_PWM, MAX_PWM);
    else drive(MAX_PWM, -MAX_PWM);
    if (now - stateStart > 450) {
      state = FORWARD;
      stateStart = now;
    }
  }
}

void loop() {
  checkStickButton();
  if (autoMode) {
    autoDrive();
  } else {
    manualDrive();
  }
  delay(10);
}
