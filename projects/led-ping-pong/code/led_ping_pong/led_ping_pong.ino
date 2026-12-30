// LED ping-pong: the light bounces across five LEDs; each end player has 300 ms to hit it back.
// Wiring: LEDs on D2..D6 through 220 Ohm each, cathodes to GND_1
//         left button D7, right button D8 (other legs to GND_2)

const int LEDS[5] = {2, 3, 4, 5, 6};
const int LEFT = 7;
const int RIGHT = 8;
const unsigned long STEP_MS = 150;
const unsigned long HIT_MS = 300;
int pos = 0;
int dir = 1;
int leftScore = 0;
int rightScore = 0;

void show() {
  for (int i = 0; i < 5; i++) digitalWrite(LEDS[i], i == pos);
}

// True if the button is pressed within HIT_MS.
bool hitWithin(int button) {
  unsigned long start = millis();
  while (millis() - start < HIT_MS) {
    if (digitalRead(button) == LOW) {
      while (digitalRead(button) == LOW) delay(5);
      return true;
    }
  }
  return false;
}

void point(bool toLeft) {
  if (toLeft) leftScore++;
  else rightScore++;
  Serial.print("left ");
  Serial.print(leftScore);
  Serial.print("  right ");
  Serial.println(rightScore);
  for (int i = 0; i < 3; i++) {
    for (int j = 0; j < 5; j++) digitalWrite(LEDS[j], HIGH);
    delay(150);
    for (int j = 0; j < 5; j++) digitalWrite(LEDS[j], LOW);
    delay(150);
  }
  pos = 2;
  dir = toLeft ? -1 : 1;
}

void setup() {
  for (int i = 0; i < 5; i++) pinMode(LEDS[i], OUTPUT);
  pinMode(LEFT, INPUT_PULLUP);
  pinMode(RIGHT, INPUT_PULLUP);
  Serial.begin(9600);
  show();
}

void loop() {
  show();
  if (pos == 4 && dir == 1) {              // the light reached the right end
    if (hitWithin(RIGHT)) dir = -1;
    else {
      point(true);
      return;
    }
  } else if (pos == 0 && dir == -1) {      // the light reached the left end
    if (hitWithin(LEFT)) dir = 1;
    else {
      point(false);
      return;
    }
  }
  delay(STEP_MS);
  pos += dir;
}
