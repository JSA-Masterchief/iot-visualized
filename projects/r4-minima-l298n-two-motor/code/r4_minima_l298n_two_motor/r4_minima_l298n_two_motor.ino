// Two gearmotors through an L298N, run from the board's 9 V VIN supply.
// The pot on A0 sets speed (PWM on E1 and E2). Hold D2 to run forward, D3 to run reverse.
const byte E1 = 5;       // enable A (PWM)
const byte M1 = 4;       // direction A
const byte E2 = 6;       // enable B (PWM)
const byte M2 = 7;       // direction B
const byte FWD_BTN = 2;
const byte REV_BTN = 3;
const byte POT_PIN = A0;
const byte RUN_LED = 8;
const int MAX_PWM = 200;     // about 80 % of full: the motors are 6 V parts on 9 V

void drive(int speed) {
  // speed > 0 forward, < 0 reverse, 0 stop
  digitalWrite(M1, speed >= 0 ? HIGH : LOW);
  digitalWrite(M2, speed >= 0 ? HIGH : LOW);
  analogWrite(E1, abs(speed));
  analogWrite(E2, abs(speed));
}

void setup() {
  pinMode(E1, OUTPUT);
  pinMode(M1, OUTPUT);
  pinMode(E2, OUTPUT);
  pinMode(M2, OUTPUT);
  pinMode(FWD_BTN, INPUT_PULLUP);
  pinMode(REV_BTN, INPUT_PULLUP);
  pinMode(RUN_LED, OUTPUT);
  drive(0);
}

void loop() {
  int pwm = map(analogRead(POT_PIN), 0, 1023, 0, MAX_PWM);
  bool fwd = digitalRead(FWD_BTN) == LOW;
  bool rev = digitalRead(REV_BTN) == LOW;

  if (fwd && !rev) {
    drive(pwm);
  } else if (rev && !fwd) {
    drive(-pwm);
  } else {
    drive(0);
  }
  digitalWrite(RUN_LED, (fwd != rev) ? HIGH : LOW);
  delay(20);
}
