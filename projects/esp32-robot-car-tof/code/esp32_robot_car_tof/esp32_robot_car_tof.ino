// Obstacle-avoiding robot car on a LOLIN D32 with a TB6612FNG driver.
// Driver: AI1 GPIO25, AI2 GPIO33, PWMA GPIO32 (left motor),
//         BI1 GPIO27, BI2 GPIO14, PWMB GPIO26 (right motor). STBY tied to 3V3.
// Grove ultrasonic on GPIO19 (3V3 supply). Sweep servo on GPIO23 (5 V from USB).
// Start button on GPIO4 (to GND).

const int AI1 = 25, AI2 = 33, PWMA = 32;
const int BI1 = 27, BI2 = 14, PWMB = 26;
const int SWEEP_PIN = 23;
const int EYE_PIN = 19;
const int BTN_PIN = 4;
const int OBSTACLE_CM = 20;
const int SPEED = 170;             // 0 to 255

bool running = false;
bool lastBtn = HIGH;

void setMotor(int in1, int in2, int pwm, int speed) {
  if (speed > 0) {
    digitalWrite(in1, HIGH);
    digitalWrite(in2, LOW);
  } else if (speed < 0) {
    digitalWrite(in1, LOW);
    digitalWrite(in2, HIGH);
  } else {
    digitalWrite(in1, LOW);
    digitalWrite(in2, LOW);
  }
  ledcWrite(pwm, constrain(abs(speed), 0, 255));
}

// left and right speeds from -255 (full reverse) to 255 (full forward)
void drive(int left, int right) {
  setMotor(AI1, AI2, PWMA, left);
  setMotor(BI1, BI2, PWMB, right);
}

void stopCar() { drive(0, 0); }

void setServo(int deg) {
  int us = 500 + deg * 2000 / 180;
  ledcWrite(SWEEP_PIN, (uint32_t)us * 65535UL / 20000UL);
}

// Distance in centimetres from the Grove ultrasonic ranger, or -1 if no echo.
int distanceCm() {
  pinMode(EYE_PIN, OUTPUT);
  digitalWrite(EYE_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(EYE_PIN, HIGH);
  delayMicroseconds(5);
  digitalWrite(EYE_PIN, LOW);
  pinMode(EYE_PIN, INPUT);
  unsigned long us = pulseIn(EYE_PIN, HIGH, 30000);
  if (us == 0) return -1;
  return us / 58;
}

int lookAt(int deg) {
  setServo(deg);
  delay(350);
  int d = distanceCm();
  return d < 0 ? 400 : d;
}

void avoid() {
  stopCar();
  int left = lookAt(160);
  int right = lookAt(20);
  setServo(90);
  delay(200);
  Serial.printf("obstacle: left %d cm, right %d cm\n", left, right);
  if (left > right) {
    drive(-SPEED, SPEED);            // turn left on the spot
  } else {
    drive(SPEED, -SPEED);            // turn right on the spot
  }
  delay(550);
  stopCar();
}

void setup() {
  Serial.begin(115200);
  pinMode(AI1, OUTPUT);
  pinMode(AI2, OUTPUT);
  pinMode(BI1, OUTPUT);
  pinMode(BI2, OUTPUT);
  pinMode(BTN_PIN, INPUT_PULLUP);
  ledcAttach(PWMA, 5000, 8);
  ledcAttach(PWMB, 5000, 8);
  ledcAttach(SWEEP_PIN, 50, 16);
  stopCar();
  setServo(90);
}

void loop() {
  bool b = digitalRead(BTN_PIN);
  if (lastBtn == HIGH && b == LOW) {
    running = !running;
    delay(30);
    Serial.println(running ? "Start" : "Stop");
  }
  lastBtn = b;

  if (!running) {
    stopCar();
    delay(50);
    return;
  }

  int d = distanceCm();
  if (d > 0 && d < OBSTACLE_CM) {
    avoid();
  } else {
    drive(SPEED, SPEED);
    delay(30);
  }
}
