// Doorbell on a Pimoroni Tiny 2040. Passive buzzer on GP0, button on GP1 (pull-up,
// pressed = LOW), LED on GP2. Each press plays a two-note chime.
const int BUZZER_PIN = 0;
const int BELL_PIN = 1;
const int LAMP_PIN = 2;
const int NOTE_HIGH = 880;
const int NOTE_LOW = 660;

bool lastBell = HIGH;

void chime() {
  digitalWrite(LAMP_PIN, HIGH);
  tone(BUZZER_PIN, NOTE_HIGH, 400);
  delay(450);
  tone(BUZZER_PIN, NOTE_LOW, 600);
  delay(650);
  digitalWrite(LAMP_PIN, LOW);
}

void setup() {
  pinMode(BELL_PIN, INPUT_PULLUP);
  pinMode(LAMP_PIN, OUTPUT);
  digitalWrite(LAMP_PIN, LOW);
  Serial.begin(115200);
}

void loop() {
  bool b = digitalRead(BELL_PIN);
  if (lastBell == HIGH && b == LOW) {
    Serial.println("ding dong");
    chime();
  }
  lastBell = b;
  delay(20);
}
