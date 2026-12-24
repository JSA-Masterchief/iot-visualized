// Play a scale on a passive buzzer with tone().
// Wiring: D8 -> 100 Ohm -> buzzer +; buzzer - -> GND

const int NOTES[] = {262, 294, 330, 349, 392, 440, 494, 523};

void setup() {}

void loop() {
  for (int i = 0; i < 8; i++) { tone(8, NOTES[i], 200); delay(250); }
  delay(1000);
}
