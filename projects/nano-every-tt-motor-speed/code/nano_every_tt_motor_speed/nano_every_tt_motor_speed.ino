// Pot-controlled TT gear motor through a DRV8833. The pot on A0 sets speed (0 to 255 PWM),
// the button on D2 toggles direction. D9 drives forward and D10 reverse, the other input LOW.
const byte IN_FWD = 9;
const byte IN_REV = 10;
const byte POT_PIN = A0;
const byte DIR_BTN = 2;

bool forward = true;
int lastBtn = HIGH;

void setup() {
  pinMode(DIR_BTN, INPUT_PULLUP);
  Serial.begin(9600);
}

void loop() {
  int b = digitalRead(DIR_BTN);
  if (lastBtn == HIGH && b == LOW) {
    forward = !forward;
    delay(200);
  }
  lastBtn = b;

  int pwm = map(analogRead(POT_PIN), 0, 1023, 0, 255);
  if (forward) {
    analogWrite(IN_REV, 0);
    analogWrite(IN_FWD, pwm);
  } else {
    analogWrite(IN_FWD, 0);
    analogWrite(IN_REV, pwm);
  }

  Serial.print(forward ? "forward " : "reverse ");
  Serial.println(pwm);
  delay(50);
}
