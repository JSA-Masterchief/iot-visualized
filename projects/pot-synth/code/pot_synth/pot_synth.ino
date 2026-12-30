// Pot synth: hold the button to play; the pot sets the pitch from 200 to 2000 Hz.
// Wiring: pot CCW -> GND_1, wiper -> A0, CW -> 5V
//         button on D2 (other leg GND_2)
//         buzzer SIG -> D8, VCC -> 5V, GND -> GND_3

const int POT = A0;
const int HOLD = 2;
const int BUZZER = 8;
bool playing = false;

void setup() {
  pinMode(HOLD, INPUT_PULLUP);
}

void loop() {
  if (digitalRead(HOLD) == LOW) {
    int hz = map(analogRead(POT), 0, 1023, 200, 2000);
    tone(BUZZER, hz);
    playing = true;
  } else if (playing) {
    noTone(BUZZER);
    playing = false;
  }
  delay(10);
}
