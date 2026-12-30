// Quiz buzzer: the first player to press wins; their light stays on for 3 seconds.
// Wiring: buttons on D2 (player 1) and D3 (player 2), other legs to GND_1
//         LEDs on D4 and D5 through 220 Ohm, cathodes to GND_2
//         buzzer SIG -> D6, VCC -> 5V, GND -> GND_3

const int BUTTON[2] = {2, 3};
const int LIGHT[2] = {4, 5};
const int BUZZER = 6;

void setup() {
  for (int i = 0; i < 2; i++) {
    pinMode(BUTTON[i], INPUT_PULLUP);
    pinMode(LIGHT[i], OUTPUT);
  }
  Serial.begin(9600);
}

void loop() {
  digitalWrite(LIGHT[0], LOW);
  digitalWrite(LIGHT[1], LOW);
  Serial.println("ready");
  delay(1000);

  int winner = -1;
  while (winner < 0) {                     // wait for the first press
    for (int i = 0; i < 2; i++) {
      if (digitalRead(BUTTON[i]) == LOW) {
        winner = i;
        break;
      }
    }
  }
  digitalWrite(LIGHT[winner], HIGH);
  tone(BUZZER, 1200, 300);
  Serial.print("player ");
  Serial.print(winner + 1);
  Serial.println(" buzzed in");
  delay(3000);
}
