// Hold-to-spray pump on the Pico. Button on GP14 (pull-up, pressed = LOW).
// TB6612 channel 1: DIR1 GP10, PWM1 GP11, pump on M1. The pump stops after
// MAX_RUN_MS even if the button stays held.
const int BUTTON_PIN = 14;
const int DIR1 = 10;
const int PWM1 = 11;
const int PUMP_SPEED = 170;             // 0 to 255, gentle for a 3 V pump
const unsigned long MAX_RUN_MS = 10000;

bool running = false;
unsigned long startedAt = 0;
bool blocked = false;                   // true after a timeout until the button is released

void pumpOn() {
  digitalWrite(DIR1, HIGH);
  analogWrite(PWM1, PUMP_SPEED);
  running = true;
}

void pumpOff() {
  analogWrite(PWM1, 0);
  running = false;
}

void setup() {
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  pinMode(DIR1, OUTPUT);
  pinMode(PWM1, OUTPUT);
  pumpOff();
  Serial.begin(115200);
}

void loop() {
  bool held = digitalRead(BUTTON_PIN) == LOW;

  if (!held) {
    blocked = false;
    if (running) pumpOff();
  } else if (!blocked) {
    if (!running) {
      startedAt = millis();
      pumpOn();
      Serial.println("spray on");
    }
    if (millis() - startedAt >= MAX_RUN_MS) {
      pumpOff();
      blocked = true;
      Serial.println("timeout: release the button");
    }
  }
  delay(20);
}
