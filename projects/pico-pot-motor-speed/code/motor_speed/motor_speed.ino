// Motor speed knob on the Pico. TB6612 channel 1: DIR1 GP10, PWM1 GP11, motor on M1.
// Knob wiper on ADC0 (GP26) sets the speed. Direction button on GP14 toggles forward/reverse.
const int DIR1 = 10;
const int PWM1 = 11;
const int KNOB_PIN = 26;
const int FLIP_PIN = 14;

bool forward = true;
bool lastFlip = HIGH;

void setup() {
  pinMode(DIR1, OUTPUT);
  pinMode(PWM1, OUTPUT);
  pinMode(FLIP_PIN, INPUT_PULLUP);
  analogReadResolution(10);
  Serial.begin(115200);
}

void loop() {
  bool f = digitalRead(FLIP_PIN);
  if (lastFlip == HIGH && f == LOW) {
    forward = !forward;
    delay(30);
  }
  lastFlip = f;

  int raw = analogRead(KNOB_PIN);       // 0 to 1023
  int speed = raw / 4;                  // 0 to 255
  digitalWrite(DIR1, forward ? HIGH : LOW);
  analogWrite(PWM1, speed);

  Serial.print("speed ");
  Serial.print(speed);
  Serial.println(forward ? "  forward" : "  reverse");
  delay(50);
}
