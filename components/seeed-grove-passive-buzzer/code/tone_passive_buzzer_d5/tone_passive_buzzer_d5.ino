// Play a tone on the Grove passive buzzer connected to D5 (the wiki's sketch uses pin 5).
// The wiki: passive buzzer, resonant frequency 2700 Hz, supply 3 V to 5 V. A passive buzzer needs a tone signal.
// Wiring: VCC -> 5V, GND -> GND, SIG -> D5.
const int BUZZER_PIN = 5;

void setup() {
  pinMode(BUZZER_PIN, OUTPUT);
}

void loop() {
  tone(BUZZER_PIN, 2700, 300);
  delay(600);
  tone(BUZZER_PIN, 1800, 300);
  delay(600);
}
