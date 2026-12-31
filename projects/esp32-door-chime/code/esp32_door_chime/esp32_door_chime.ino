// Two-note door chime on an ESP32 DevKitM-1.
// Button on GPIO13 (pull-up, to GND), passive buzzer on GPIO25, LED on GPIO26.

const int BTN_PIN = 13;
const int BUZZ_PIN = 25;
const int LED_PIN = 26;

bool lastBtn = HIGH;

void note(int freq, int ms) {
  ledcWriteTone(BUZZ_PIN, freq);
  delay(ms);
  ledcWriteTone(BUZZ_PIN, 0);
  delay(40);
}

void chime() {
  digitalWrite(LED_PIN, HIGH);
  note(1319, 350);   // E6
  note(1047, 500);   // C6
  digitalWrite(LED_PIN, LOW);
}

void setup() {
  Serial.begin(115200);
  pinMode(BTN_PIN, INPUT_PULLUP);
  pinMode(LED_PIN, OUTPUT);
  ledcAttach(BUZZ_PIN, 1000, 8);
  ledcWriteTone(BUZZ_PIN, 0);
}

void loop() {
  bool b = digitalRead(BTN_PIN);
  if (lastBtn == HIGH && b == LOW) {   // one chime per press
    delay(20);
    chime();
  }
  lastBtn = b;
  delay(10);
}
