// Button lights an LED on the Raspberry Pi Pico 2.
// Button: GP14 (pin 19) to GND, using the internal pull-up. Pressed reads LOW.
// LED: GP15 (pin 20) through 220 Ohm to GND.

const uint8_t BUTTON_PIN = 14;
const uint8_t LED_PIN = 15;
const uint32_t DEBOUNCE_MS = 10;  // tune on the bench: raise it if one press flickers

int lastRaw = HIGH;   // what the pin read on the last loop
int stable = HIGH;    // the level we accepted after debouncing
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
    Serial.println(pressed ? "pressed" : "released");
  }
}
