// Pot bar graph on the Arduino Uno WiFi Rev2.
// Five LEDs on D2 to D6 show the pot on A0 as a bar, or as a single dot.
// The button on D7 switches between the two modes.
const int LED_PINS[5] = {2, 3, 4, 5, 6};
const int POT_PIN = A0;
const int MODE_BUTTON = 7;

bool dotMode = false;
bool lastButton = HIGH;

void showLevel(int level) {
  for (int i = 0; i < 5; i++) {
    bool on;
    if (dotMode) {
      on = (i == level);
    } else {
      on = (i <= level);
    }
    digitalWrite(LED_PINS[i], on ? HIGH : LOW);
  }
}

void setup() {
  for (int i = 0; i < 5; i++) {
    pinMode(LED_PINS[i], OUTPUT);
  }
  pinMode(MODE_BUTTON, INPUT_PULLUP);
}

void loop() {
  bool button = digitalRead(MODE_BUTTON);
  if (button == LOW && lastButton == HIGH) {
    dotMode = !dotMode;
    delay(30);
  }
  lastButton = button;

  int raw = analogRead(POT_PIN);                 // 0..1023
  int level = map(raw, 0, 1023, 0, 4);           // 0..4 = five LEDs
  showLevel(level);
  delay(20);
}
