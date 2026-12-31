// Silent focus timer on an ESP32 DevKitC.
// Transistor base on GPIO25 (through 1 kOhm). Vibration motor on the collector.
// Button on GPIO17 (to GND) starts or restarts the cycle.

const int MOTOR_PIN = 25;
const int BTN_PIN = 17;
const unsigned long FOCUS_MIN = 25;
const unsigned long BREAK_MIN = 5;

enum Phase { IDLE, FOCUS, BREAK };
Phase phase = IDLE;
unsigned long phaseStart = 0;
bool lastBtn = HIGH;

void buzz(int times) {
  for (int i = 0; i < times; i++) {
    digitalWrite(MOTOR_PIN, HIGH);
    delay(400);
    digitalWrite(MOTOR_PIN, LOW);
    delay(250);
  }
}

void startPhase(Phase p) {
  phase = p;
  phaseStart = millis();
  if (p == FOCUS) {
    Serial.println("Focus: 25 minutes");
    buzz(3);
  } else if (p == BREAK) {
    Serial.println("Break: 5 minutes");
    buzz(2);
  }
}

void setup() {
  Serial.begin(115200);
  pinMode(MOTOR_PIN, OUTPUT);
  pinMode(BTN_PIN, INPUT_PULLUP);
  digitalWrite(MOTOR_PIN, LOW);
}

void loop() {
  bool b = digitalRead(BTN_PIN);
  if (lastBtn == HIGH && b == LOW) {
    delay(30);
    startPhase(FOCUS);
  }
  lastBtn = b;

  unsigned long elapsedMin = (millis() - phaseStart) / 60000UL;
  if (phase == FOCUS && elapsedMin >= FOCUS_MIN) startPhase(BREAK);
  if (phase == BREAK && elapsedMin >= BREAK_MIN) {
    phase = IDLE;
    Serial.println("Cycle done. Press the button to start again.");
  }
  delay(100);
}
