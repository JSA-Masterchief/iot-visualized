// Two-sensor line follower on the Pico. Line sensors: left GP14, right GP15.
// TB6612: left motor DIR1 GP10 and PWM1 GP11, right motor DIR2 GP12 and PWM2 GP13.
// Buzzer on GP16 chirps while the car searches for a lost line.
const int LEFT_EYE = 14;
const int RIGHT_EYE = 15;
const int DIR_L = 10, PWM_L = 11;
const int DIR_R = 12, PWM_R = 13;
const int BUZZER_PIN = 16;
const int LINE_ON = HIGH;        // the level the sensor gives on the dark line: check yours
const int BASE_SPEED = 150;      // 0 to 255
const int TURN_SPEED = 110;
const int SEARCH_SPEED = 120;
const unsigned long SEARCH_MS = 1500;

void drive(int leftSpeed, int rightSpeed) {
  digitalWrite(DIR_L, leftSpeed >= 0 ? HIGH : LOW);
  digitalWrite(DIR_R, rightSpeed >= 0 ? HIGH : LOW);
  analogWrite(PWM_L, abs(leftSpeed));
  analogWrite(PWM_R, abs(rightSpeed));
}

void stopCar() {
  analogWrite(PWM_L, 0);
  analogWrite(PWM_R, 0);
}

void setup() {
  pinMode(LEFT_EYE, INPUT);
  pinMode(RIGHT_EYE, INPUT);
  pinMode(DIR_L, OUTPUT);
  pinMode(DIR_R, OUTPUT);
  pinMode(PWM_L, OUTPUT);
  pinMode(PWM_R, OUTPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  stopCar();
  Serial.begin(115200);
  delay(1000);                   // time to place the car on the line
}

void loop() {
  bool l = digitalRead(LEFT_EYE) == LINE_ON;
  bool r = digitalRead(RIGHT_EYE) == LINE_ON;
  Serial.print(l ? "L" : "-");
  Serial.println(r ? "R" : "-");

  if (l && r) {
    drive(BASE_SPEED, BASE_SPEED);          // both on the line: straight on
  } else if (l) {
    drive(TURN_SPEED, BASE_SPEED);          // line under the left sensor: steer left
  } else if (r) {
    drive(BASE_SPEED, TURN_SPEED);          // line under the right sensor: steer right
  } else {
    // Lost the line: search by spinning on the spot in one direction, then the other.
    static bool spinLeft = true;
    static unsigned long spinStart = millis();
    if (millis() - spinStart > SEARCH_MS) {
      spinLeft = !spinLeft;
      spinStart = millis();
    }
    if (spinLeft) drive(-SEARCH_SPEED, SEARCH_SPEED);
    else drive(SEARCH_SPEED, -SEARCH_SPEED);
    digitalWrite(BUZZER_PIN, (millis() / 200) % 2);
    delay(10);
    digitalWrite(BUZZER_PIN, LOW);
    return;
  }
  digitalWrite(BUZZER_PIN, LOW);
  delay(10);
}
