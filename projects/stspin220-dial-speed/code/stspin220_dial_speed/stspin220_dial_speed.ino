// Stepper speed dial with an STSPIN220 breakout.
// Wiring: STEP D2, DIR D3, EN D4, pot wiper A0, button D5 to GND.
// The motor runs from the barrel jack on VMOT, not from the Uno.

const int PIN_STEP = 2;
const int PIN_DIR = 3;
const int PIN_EN = 4;
const int PIN_BUTTON = 5;
const int PIN_DIAL = A0;

bool running = false;
bool stepLevel = false;
unsigned long lastToggle = 0;
bool lastButton = HIGH;

void setup() {
  pinMode(PIN_STEP, OUTPUT);
  pinMode(PIN_DIR, OUTPUT);
  pinMode(PIN_EN, OUTPUT);
  pinMode(PIN_BUTTON, INPUT_PULLUP);
  digitalWrite(PIN_STEP, LOW);
  digitalWrite(PIN_DIR, HIGH);     // clockwise
  digitalWrite(PIN_EN, LOW);       // outputs off until the motor should run
  Serial.begin(9600);
  Serial.println("STSPIN220 speed dial ready. Press the button to start.");
}

// Half-period of one microstep in microseconds: slow at one end of the pot, fast at the other.
unsigned long halfPeriodUs() {
  int raw = analogRead(PIN_DIAL);            // 0 to 1023
  return map(raw, 0, 1023, 1500, 150);
}

void loop() {
  bool button = digitalRead(PIN_BUTTON);
  if (lastButton == HIGH && button == LOW && millis() - lastToggle > 200) {
    running = !running;
    lastToggle = millis();
    digitalWrite(PIN_EN, running ? HIGH : LOW);   // EN is active high
    Serial.println(running ? "running" : "stopped");
  }
  lastButton = button;

  if (!running) {
    delay(10);
    return;
  }

  unsigned long us = halfPeriodUs();
  stepLevel = !stepLevel;
  digitalWrite(PIN_STEP, stepLevel ? HIGH : LOW);
  delayMicroseconds(us);
}
