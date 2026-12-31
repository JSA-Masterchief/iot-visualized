// Simon memory game on a SparkFun Thing Plus ESP32.
// Buttons: GPIO27, GPIO33, GPIO32, GPIO21 (pull-up, to GND).
// LEDs: GPIO14, GPIO25, GPIO26, GPIO4 (through 220 Ohm). Buzzer: GPIO18.

const int PADS = 4;
const int BTN[PADS] = {27, 33, 32, 21};
const int LED[PADS] = {14, 25, 26, 4};
const int TONES[PADS] = {523, 659, 784, 880};   // C5, E5, G5, A5
const int BUZZ_PIN = 18;
const int MAX_ROUND = 20;
const int STEP_MS = 500;

int sequence[MAX_ROUND];
int roundNo = 0;

void padOn(int pad, int ms) {
  digitalWrite(LED[pad], HIGH);
  ledcWriteTone(BUZZ_PIN, TONES[pad]);
  delay(ms);
  digitalWrite(LED[pad], LOW);
  ledcWriteTone(BUZZ_PIN, 0);
  delay(120);
}

void playSequence() {
  delay(500);
  for (int i = 0; i <= roundNo; i++) padOn(sequence[i], STEP_MS);
}

// Returns the pad index (0..3) of a button press, or -1 if none.
int readPress() {
  for (int i = 0; i < PADS; i++) {
    if (digitalRead(BTN[i]) == LOW) {
      delay(25);
      while (digitalRead(BTN[i]) == LOW) delay(5);   // wait for release
      padOn(i, 120);
      return i;
    }
  }
  return -1;
}

void gameOver() {
  for (int i = 0; i < 3; i++) {
    ledcWriteTone(BUZZ_PIN, 180);
    delay(300);
    ledcWriteTone(BUZZ_PIN, 0);
    delay(150);
  }
  Serial.print("Game over. Score: ");
  Serial.println(roundNo);
  roundNo = 0;
}

void waitForAnyButton() {
  while (true) {
    for (int i = 0; i < PADS; i++) {
      if (digitalRead(BTN[i]) == LOW) {
        delay(40);
        while (digitalRead(BTN[i]) == LOW) delay(5);
        return;
      }
    }
    delay(10);
  }
}

void newGame() {
  randomSeed(analogRead(34) + micros());   // GPIO34 floats, so its noise seeds the game
  roundNo = 0;
  for (int i = 0; i < MAX_ROUND; i++) sequence[i] = random(PADS);
}

void setup() {
  Serial.begin(115200);
  for (int i = 0; i < PADS; i++) {
    pinMode(BTN[i], INPUT_PULLUP);
    pinMode(LED[i], OUTPUT);
    digitalWrite(LED[i], LOW);
  }
  ledcAttach(BUZZ_PIN, 1000, 8);
  ledcWriteTone(BUZZ_PIN, 0);
  Serial.println("Simon: press any button to start");
  waitForAnyButton();
  newGame();
}

void loop() {
  playSequence();
  for (int i = 0; i <= roundNo; i++) {
    int p = readPress();
    if (p != sequence[i]) {
      gameOver();
      Serial.println("Press any button to play again");
      waitForAnyButton();
      newGame();
      return;
    }
  }
  roundNo++;
  Serial.print("Round ");
  Serial.println(roundNo);
  if (roundNo >= MAX_ROUND) {
    Serial.println("You win!");
    waitForAnyButton();
    newGame();
  }
  delay(400);
}
