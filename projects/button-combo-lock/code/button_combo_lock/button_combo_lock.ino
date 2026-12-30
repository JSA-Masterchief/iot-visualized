// Combination lock: press three buttons in the right order to open a servo latch.
// Wiring: buttons on D2, D3, D4 (other legs to GND_1)
//         LED 'ok' on D5, LED 'bad' on D6, each through 220 Ohm to GND_2
//         servo SIG -> D9, VCC -> 5V, GND -> GND_3
// Library: Servo

#include <Servo.h>

const int KEYS[3] = {2, 3, 4};
const int OK_LED = 5;
const int BAD_LED = 6;
const int LATCH_PIN = 9;
const int CODE[3] = {1, 2, 0};     // button numbers: 0 = left, 1 = middle, 2 = right
Servo latch;

int waitForPress() {
  while (true) {
    for (int i = 0; i < 3; i++) {
      if (digitalRead(KEYS[i]) == LOW) {
        delay(30);                                    // debounce
        while (digitalRead(KEYS[i]) == LOW) delay(10); // wait for release
        return i;
      }
    }
  }
}

void setup() {
  for (int i = 0; i < 3; i++) pinMode(KEYS[i], INPUT_PULLUP);
  pinMode(OK_LED, OUTPUT);
  pinMode(BAD_LED, OUTPUT);
  latch.attach(LATCH_PIN);
  latch.write(0);
  Serial.begin(9600);
}

void loop() {
  int entered[3];
  for (int n = 0; n < 3; n++) entered[n] = waitForPress();

  bool right = true;
  for (int n = 0; n < 3; n++) {
    if (entered[n] != CODE[n]) right = false;
  }

  if (right) {
    Serial.println("open");
    digitalWrite(OK_LED, HIGH);
    latch.write(90);
    delay(4000);
    latch.write(0);
    digitalWrite(OK_LED, LOW);
  } else {
    Serial.println("wrong code");
    for (int k = 0; k < 3; k++) {
      digitalWrite(BAD_LED, HIGH);
      delay(150);
      digitalWrite(BAD_LED, LOW);
      delay(150);
    }
  }
}
