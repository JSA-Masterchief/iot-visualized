// Reaction timer on the Nucleo-64 F401RE.
// Press the button to start a round. After a random 2-5 s wait the LED on
// D8 lights, and the time to the next press is printed. A press before the
// LED is a false start: the buzzer on D9 sounds and the round restarts.
const int LED_PIN = 8;
const int BUTTON_PIN = 2;
const int BUZZER_PIN = 9;

enum Phase { IDLE, WAITING, GO };
Phase phase = IDLE;
unsigned long waitUntil = 0;
unsigned long goAt = 0;
bool lastButton = HIGH;

bool pressedNow() {
  bool b = digitalRead(BUTTON_PIN);
  bool edge = (b == LOW && lastButton == HIGH);
  lastButton = b;
  return edge;
}

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  pinMode(BUZZER_PIN, OUTPUT);
  randomSeed(analogRead(A0));          // a floating pin gives a different seed each time
  Serial.println("press the button to start");
}

void loop() {
  bool press = pressedNow();

  switch (phase) {
    case IDLE:
      if (press) {
        digitalWrite(LED_PIN, LOW);
        waitUntil = millis() + random(2000, 5001);
        phase = WAITING;
        Serial.println("wait for the light...");
      }
      break;

    case WAITING:
      if (press) {                       // false start
        tone(BUZZER_PIN, 300, 400);
        Serial.println("false start, press to try again");
        phase = IDLE;
      } else if (millis() >= waitUntil) {
        digitalWrite(LED_PIN, HIGH);
        goAt = millis();
        phase = GO;
      }
      break;

    case GO:
      if (press) {
        unsigned long reaction = millis() - goAt;
        digitalWrite(LED_PIN, LOW);
        tone(BUZZER_PIN, 1500, 80);
        Serial.print("reaction ms: ");
        Serial.println(reaction);
        phase = IDLE;
      }
      break;
  }
  delay(2);
}
