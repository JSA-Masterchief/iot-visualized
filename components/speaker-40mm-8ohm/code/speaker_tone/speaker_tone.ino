// Play a melody through an 8 ohm speaker on pin 9 (tone() is built in).
// Wiring: speaker terminal 1 -> pin 9 through 100 Ohm; terminal 2 -> GND.
// A bare pin gives a quiet sound; an amplifier board gives a loud one.

const int SPK = 9;
const int notes[] = {523, 587, 659, 698, 784};

void setup() {}

void loop() {
  for (int i = 0; i < 5; i++) {
    tone(SPK, notes[i], 300);
    delay(400);
  }
  delay(1000);
}
