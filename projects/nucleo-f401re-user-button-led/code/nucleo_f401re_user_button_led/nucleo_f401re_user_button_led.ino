// User button B1 drives the user LED LD2 on the Nucleo-64 F401RE.
// USER_BTN is PC13 (B1) and LED_BUILTIN is PA5 (LD2), both defined by the STM32 core.
// The LED follows the button: it is lit while the button reads "pressed".

const uint32_t DEBOUNCE_MS = 20;  // tune on the bench: raise it if one press reports twice

int lastRaw = HIGH;
int stable = HIGH;
uint32_t changedAt = 0;

void setup() {
  pinMode(USER_BTN, INPUT_PULLUP);
  pinMode(LED_BUILTIN, OUTPUT);
  digitalWrite(LED_BUILTIN, LOW);
  Serial.begin(115200);
}

void loop() {
  int raw = digitalRead(USER_BTN);
  if (raw != lastRaw) {
    lastRaw = raw;
    changedAt = millis();
  }

  if (raw != stable && millis() - changedAt >= DEBOUNCE_MS) {
    stable = raw;
    bool pressed = (stable == LOW);
    digitalWrite(LED_BUILTIN, pressed ? HIGH : LOW);
    Serial.println(pressed ? "pressed" : "released");
  }
}
