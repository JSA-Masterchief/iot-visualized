// Pocket timer on the Adafruit Trinket M0.
// Short press: start or pause. Long press (over 1 s): reset.
// The LED blinks while running and the buzzer beeps at zero.

const int BUTTON_PIN = 0;
const int LED_PIN = 2;
const int BUZZER_PIN = 1;
const unsigned long TOTAL_MS = 60000;   // one minute

bool running = false;
bool buttonWasDown = false;
unsigned long pressStart = 0;
unsigned long remaining = TOTAL_MS;
unsigned long lastTick = 0;
unsigned long lastBlink = 0;
unsigned long lastPrint = 0;
bool ledOn = false;

void alarm() {
  for (int i = 0; i < 3; i++) {
    tone(BUZZER_PIN, 2000, 250);
    delay(400);
  }
  digitalWrite(LED_PIN, HIGH);
}

void setup() {
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  pinMode(LED_PIN, OUTPUT);
  Serial.begin(115200);
}

void loop() {
  bool down = (digitalRead(BUTTON_PIN) == LOW);
  if (down && !buttonWasDown) {
    pressStart = millis();
  }
  if (!down && buttonWasDown) {
    if (millis() - pressStart > 1000) {          // long press: reset
      running = false;
      remaining = TOTAL_MS;
      digitalWrite(LED_PIN, LOW);
      Serial.println("reset");
    } else {                                      // short press: start or pause
      running = !running;
      lastTick = millis();
      Serial.println(running ? "start" : "pause");
    }
  }
  buttonWasDown = down;

  if (running) {
    unsigned long now = millis();
    unsigned long elapsed = now - lastTick;
    lastTick = now;

    if (remaining > elapsed) {
      remaining -= elapsed;
    } else {
      remaining = 0;
      running = false;
      Serial.println("time up");
      alarm();
    }

    if (now - lastBlink >= 500) {
      lastBlink = now;
      ledOn = !ledOn;
      digitalWrite(LED_PIN, ledOn);
    }
    if (now - lastPrint >= 1000) {
      lastPrint = now;
      Serial.println(remaining / 1000);
    }
  }
}
