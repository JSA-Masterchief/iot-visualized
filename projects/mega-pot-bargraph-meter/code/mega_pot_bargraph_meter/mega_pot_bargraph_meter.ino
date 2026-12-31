// Pot bar graph meter: ten bars on D22 to D31 follow the pot on A0.
// The button (D32) switches between a bar meter and a single moving dot.
const byte BAR_PINS[10] = {22, 23, 24, 25, 26, 27, 28, 29, 30, 31};
const byte POT_PIN = A0;
const byte MODE_BTN = 32;

bool dotMode = false;
int lastBtn = HIGH;

void setup() {
  for (byte i = 0; i < 10; i++) {
    pinMode(BAR_PINS[i], OUTPUT);
    digitalWrite(BAR_PINS[i], LOW);
  }
  pinMode(MODE_BTN, INPUT_PULLUP);
}

void loop() {
  int b = digitalRead(MODE_BTN);
  if (lastBtn == HIGH && b == LOW) {
    dotMode = !dotMode;
    delay(200);
  }
  lastBtn = b;

  int level = map(analogRead(POT_PIN), 0, 1023, 0, 10);   // 0 to 10 bars
  for (byte i = 0; i < 10; i++) {
    bool on;
    if (dotMode) {
      on = (i == level - 1);            // one bar lit: the top of the level
    } else {
      on = (i < level);                 // bars from the bottom up
    }
    digitalWrite(BAR_PINS[i], on ? HIGH : LOW);
  }
  delay(30);
}
