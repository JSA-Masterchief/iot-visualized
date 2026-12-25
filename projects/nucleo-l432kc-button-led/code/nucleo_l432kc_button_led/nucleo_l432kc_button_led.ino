// Button lights an LED on the Nucleo-32 L432KC.
// Button: D2 to GND_1, using the internal pull-up. Pressed reads LOW.
// LED: D9 through 220 Ohm to GND_2.

const uint8_t BUTTON_PIN = 2;
const uint8_t LED_PIN = 9;
const uint32_t DEBOUNCE_MS = 10;  // tune on the bench: raise it if one press flickers

int lastRaw = HIGH;
int stable = HIGH;
uint32_t changedAt = 0;

void setup() {
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  pinMode(LED_PIN, OUTPUT);
  digitalWrite(LED_PIN, LOW);
  Serial.begin(115200);
}

void loop() {
  int raw = digitalRead(BUTTON_PIN);
  if (raw != lastRaw) {
    lastRaw = raw;
    changedAt = millis();
  }

  if (raw != stable && millis() - changedAt >= DEBOUNCE_MS) {
    stable = raw;
    bool pressed = (stable == LOW);
    digitalWrite(LED_PIN, pressed ? HIGH : LOW);
    digitalWrite(LED_BUILTIN, pressed ? HIGH : LOW);
    Serial.println(pressed ? "pressed" : "released");
  }
}
