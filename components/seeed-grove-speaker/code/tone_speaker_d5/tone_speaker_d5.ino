// Play a rising and falling tone on the Grove speaker on D5.
// The wiki: the sound follows the frequency of the input signal (PWM or digital write).
// The wiki's text does not name the pin for this example, so D5 is used here.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D5.
const int SPEAKER_PIN = 5;

void setup() {
  pinMode(SPEAKER_PIN, OUTPUT);
}

void loop() {
  for (int f = 400; f <= 1200; f += 100) {
    tone(SPEAKER_PIN, f, 120);
    delay(130);
  }
  noTone(SPEAKER_PIN);
  delay(500);
}
