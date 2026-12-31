// Two-wheel line follower with a TB6612FNG and two digital line sensors.
// Left motor on channel A (AIN1, AIN2, PWMA); right motor on channel B (BIN1, BIN2, PWMB).
// The start button toggles the robot. Set LINE_IS_HIGH to what your sensors read over the line.
const byte LEFT_SENSOR = 30;
const byte RIGHT_SENSOR = 31;
const byte START_BTN = 32;
const byte BEEP_PIN = 33;
const byte AIN1 = 22, AIN2 = 23, PWMA = 4;
const byte BIN1 = 24, BIN2 = 25, PWMB = 5;
const bool LINE_IS_HIGH = false;     // sensor output while over the dark line
const int BASE = 140;                // forward speed, 0 to 255
const int TURN = 90;                 // speed of the slow wheel on a turn

bool running = false;
int lastStart = HIGH;

void setMotors(int left, int right) {
  // Positive is forward, negative is reverse.
  digitalWrite(AIN1, left >= 0 ? HIGH : LOW);
  digitalWrite(AIN2, left < 0 ? HIGH : LOW);
  analogWrite(PWMA, constrain(abs(left), 0, 255));
  digitalWrite(BIN1, right >= 0 ? HIGH : LOW);
  digitalWrite(BIN2, right < 0 ? HIGH : LOW);
  analogWrite(PWMB, constrain(abs(right), 0, 255));
}

bool onLine(byte pin) {
  return digitalRead(pin) == (LINE_IS_HIGH ? HIGH : LOW);
}

void setup() {
  pinMode(AIN1, OUTPUT); pinMode(AIN2, OUTPUT);
  pinMode(BIN1, OUTPUT); pinMode(BIN2, OUTPUT);
  pinMode(LEFT_SENSOR, INPUT);
  pinMode(RIGHT_SENSOR, INPUT);
  pinMode(START_BTN, INPUT_PULLUP);
  Serial.begin(9600);
  setMotors(0, 0);
}

void loop() {
  int btn = digitalRead(START_BTN);
  if (lastStart == HIGH && btn == LOW) {
    running = !running;
    tone(BEEP_PIN, running ? 2300 : 1200, 120);
    delay(250);                       // crude debounce
  }
  lastStart = btn;

  if (!running) {
    setMotors(0, 0);
    return;
  }

  bool l = onLine(LEFT_SENSOR);
  bool r = onLine(RIGHT_SENSOR);
  if (l && !r) {
    setMotors(TURN, BASE);            // line is under the left sensor: turn left
  } else if (r && !l) {
    setMotors(BASE, TURN);            // line is under the right sensor: turn right
  } else {
    setMotors(BASE, BASE);            // centred, or lost: keep straight
  }

  Serial.print(l ? "L" : "-");
  Serial.println(r ? "R" : "-");
  delay(5);
}
