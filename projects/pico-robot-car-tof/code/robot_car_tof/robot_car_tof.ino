// Obstacle-avoiding car on the Pico. TB6612 driver: DIR1 GP10, PWM1 GP11 (left),
// DIR2 GP12, PWM2 GP13 (right). VL53L0X on I2C0 (SDA GP4, SCL GP5).
// Start button on GP14, buzzer on GP15.
#include <Wire.h>
#include <Adafruit_VL53L0X.h>

const int DIR_L = 10, PWM_L = 11;
const int DIR_R = 12, PWM_R = 13;
const int START_PIN = 14;
const int BUZZER_PIN = 15;
const int SPEED = 170;          // 0 to 255
const int AVOID_MM = 150;       // turn when something is closer than this
const unsigned long BACK_MS = 500;
const unsigned long TURN_MS = 600;

Adafruit_VL53L0X lox;
bool running = false;
bool lastStart = HIGH;

// Drive one motor: dir true = forward, speed 0 stops it.
void drive(int dirPin, int pwmPin, bool forward, int speed) {
  digitalWrite(dirPin, forward ? HIGH : LOW);
  analogWrite(pwmPin, speed);
}

void stopCar() {
  analogWrite(PWM_L, 0);
  analogWrite(PWM_R, 0);
}

void forward() { drive(DIR_L, PWM_L, true, SPEED); drive(DIR_R, PWM_R, true, SPEED); }
void backward() { drive(DIR_L, PWM_L, false, SPEED); drive(DIR_R, PWM_R, false, SPEED); }
void turnRight() { drive(DIR_L, PWM_L, true, SPEED); drive(DIR_R, PWM_R, false, SPEED); }

void beep(int ms) {
  digitalWrite(BUZZER_PIN, HIGH);
  delay(ms);
  digitalWrite(BUZZER_PIN, LOW);
}

int distanceMM() {
  VL53L0X_RangingMeasurementData_t m;
  lox.rangingTest(&m, false);
  if (m.RangeStatus == 4) return 9999;   // out of range
  return m.RangeMilliMeter;
}

void setup() {
  pinMode(DIR_L, OUTPUT);
  pinMode(DIR_R, OUTPUT);
  pinMode(PWM_L, OUTPUT);
  pinMode(PWM_R, OUTPUT);
  pinMode(START_PIN, INPUT_PULLUP);
  pinMode(BUZZER_PIN, OUTPUT);
  stopCar();

  Serial.begin(115200);
  Wire.setSDA(4);
  Wire.setSCL(5);
  Wire.begin();
  if (!lox.begin()) {
    Serial.println("No VL53L0X found. Check GP4, GP5, 3V3 and GND.");
    while (true) delay(1000);
  }
}

void loop() {
  bool s = digitalRead(START_PIN);
  if (lastStart == HIGH && s == LOW) {
    running = !running;
    delay(30);
    if (!running) stopCar();
  }
  lastStart = s;

  if (!running) {
    delay(20);
    return;
  }

  int d = distanceMM();
  Serial.println(d);
  if (d < AVOID_MM) {
    stopCar();
    beep(80);
    backward();
    delay(BACK_MS);
    turnRight();
    delay(TURN_MS);
    stopCar();
  } else {
    forward();
  }
  delay(40);
}
