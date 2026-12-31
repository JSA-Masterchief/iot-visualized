// Motor speed dial on an ESP32-S3: pot wiper on GPIO1, H-bridge IA1 on GPIO6, IA2 on GPIO7,
// direction button on GPIO15 to GND.
const int POT_PIN = 1;
const int IA1_PIN = 6;      // forward PWM
const int IA2_PIN = 7;      // reverse PWM
const int FLIP_PIN = 15;
const int PWM_HZ = 20000;   // above the audible range, so the motor does not whine
const int DEAD_ZONE = 80;   // ADC counts near 0 that count as off

bool forward = true;
bool lastFlip = HIGH;
int lastDuty = -1;

void setDuty(int duty) {
  if (forward) {
    ledcWrite(IA1_PIN, duty);
    ledcWrite(IA2_PIN, 0);
  } else {
    ledcWrite(IA1_PIN, 0);
    ledcWrite(IA2_PIN, duty);
  }
}

void setup() {
  Serial.begin(115200);
  analogReadResolution(12);
  pinMode(FLIP_PIN, INPUT_PULLUP);
  ledcAttach(IA1_PIN, PWM_HZ, 8);
  ledcAttach(IA2_PIN, PWM_HZ, 8);
  setDuty(0);
}

void loop() {
  bool now = digitalRead(FLIP_PIN);
  if (lastFlip == HIGH && now == LOW) {        // reverse on each press
    forward = !forward;
    setDuty(0);
    delay(300);                                // let the motor coast before reversing
    Serial.println(forward ? "forward" : "reverse");
  }
  lastFlip = now;

  int raw = analogRead(POT_PIN);                // 0 to 4095
  int duty = 0;
  if (raw > DEAD_ZONE) duty = map(raw, DEAD_ZONE, 4095, 0, 255);
  duty = constrain(duty, 0, 255);
  if (duty != lastDuty) {
    setDuty(duty);
    lastDuty = duty;
    Serial.print("duty ");
    Serial.println(duty);
  }
  delay(20);
}
