// Two-player reaction race on a Feather ESP32-C6.
// Player 1: button 14 (to GND), LED 0 (through 220 Ohm). Player 2: button 7 (to GND), LED A4 (through 220 Ohm).
const int P1_BUTTON = 14;
const int P2_BUTTON = 7;
const int P1_LED = 0;
const int P2_LED = A4;

unsigned long goAt = 0;
bool go = false;

void setup() {
  Serial.begin(115200);
  pinMode(P1_BUTTON, INPUT_PULLUP);
  pinMode(P2_BUTTON, INPUT_PULLUP);
  pinMode(P1_LED, OUTPUT);
  pinMode(P2_LED, OUTPUT);
  randomSeed(analogRead(A0) + micros());
  Serial.println("READY");
}

void startRound() {
  digitalWrite(P1_LED, LOW);
  digitalWrite(P2_LED, LOW);
  unsigned long wait = random(2000, 5000);     // random delay so nobody can guess it
  unsigned long began = millis();
  while (millis() - began < wait) {
    if (digitalRead(P1_BUTTON) == LOW || digitalRead(P2_BUTTON) == LOW) {
      Serial.println("false start: round cancelled");
      delay(1000);
      return;
    }
    delay(5);
  }
  digitalWrite(P1_LED, HIGH);
  digitalWrite(P2_LED, HIGH);
  goAt = millis();
  go = true;
}

void loop() {
  if (!go) {
    startRound();
    return;
  }
  bool p1 = digitalRead(P1_BUTTON) == LOW;
  bool p2 = digitalRead(P2_BUTTON) == LOW;
  if (p1 || p2) {
    unsigned long ms = millis() - goAt;
    if (p1 && p2) {
      Serial.println("tie at the same time");
    } else if (p1) {
      digitalWrite(P2_LED, LOW);
      Serial.print("player 1 wins in "); Serial.print(ms); Serial.println(" ms");
    } else {
      digitalWrite(P1_LED, LOW);
      Serial.print("player 2 wins in "); Serial.print(ms); Serial.println(" ms");
    }
    delay(3000);
    go = false;
  }
}
