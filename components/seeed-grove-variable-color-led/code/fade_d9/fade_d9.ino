// Fade the Grove variable color LED on D9 up and down, as in the wiki's demo (PWM).
// Wiring: VCC -> 5V, GND -> GND, SIG -> D9 (NC not used). Turn the trim resistors on the module to change the colour.

const int LED_PIN = 9;   // D9 is a PWM pin on the Uno

void setup() {
  pinMode(LED_PIN, OUTPUT);
}

void loop() {
  for (int fade = 0; fade <= 255; fade += 5) {
    analogWrite(LED_PIN, fade);
    delay(30);
  }
  for (int fade = 255; fade >= 0; fade -= 5) {
    analogWrite(LED_PIN, fade);
    delay(30);
  }
}
