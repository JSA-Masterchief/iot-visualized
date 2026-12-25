// Simon says: repeat a growing sequence of colours with the buttons.
// Wiring: LEDs on D2..D5 (220 Ohm each, cathodes to GND_1)
//         buttons: leg 1a on D6..D9, diagonal leg 2b to GND_2
//         Grove buzzer: VCC -> 5V, GND -> GND_2, SIG -> D10
// Libraries: none (tone() is built in)

const int NUM = 4;
const int LED_PIN[NUM] = {2, 3, 4, 5};
const int BTN_PIN[NUM] = {6, 7, 8, 9};
const int BUZZER_PIN = 10;
const int NOTE_HZ[NUM] = {262, 330, 392, 523};    // C4, E4, G4, C5
const int MAX_STEPS = 32;
byte sequence[MAX_STEPS];
int length = 0;

void flash(int i, int ms) {
  digitalWrite(LED_PIN[i], HIGH);
  tone(BUZZER_PIN, NOTE_HZ[i]);
  delay(ms);
  digitalWrite(LED_PIN[i], LOW);
  noTone(BUZZER_PIN);
  delay(120);
}

int waitPress() {                               // index of the button pressed
  while (true) {
    for (int i = 0; i < NUM; i++) {
      if (digitalRead(BTN_PIN[i]) == LOW) {
        delay(30);                              // debounce
        while (digitalRead(BTN_PIN[i]) == LOW) {}
        return i;
      }
    }
  }
}

void gameOver() {
  for (int k = 0; k < 3; k++) {
    for (int i = 0; i < NUM; i++) digitalWrite(LED_PIN[i], HIGH);
    tone(BUZZER_PIN, 150);
    delay(200);
    for (int i = 0; i < NUM; i++) digitalWrite(LED_PIN[i], LOW);
    noTone(BUZZER_PIN);
    delay(200);
  }
  Serial.print("Score: ");
  Serial.println(length - 1);
  length = 0;
  delay(1000);
}

void setup() {
  for (int i = 0; i < NUM; i++) {
    pinMode(LED_PIN[i], OUTPUT);
    pinMode(BTN_PIN[i], INPUT_PULLUP);
  }
  Serial.begin(9600);
  randomSeed(micros());
}

void loop() {
  sequence[length++] = random(NUM);             // add one colour
  delay(500);
  for (int i = 0; i < length; i++) flash(sequence[i], 400);   // play the pattern
  for (int i = 0; i < length; i++) {
    int press = waitPress();
    flash(press, 150);
    if (press != sequence[i]) {
      gameOver();
      return;
    }
  }
  delay(800);
  if (length >= MAX_STEPS) length = 0;          // start over if the sequence gets too long
}
