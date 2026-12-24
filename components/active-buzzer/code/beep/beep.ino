// Beep an active buzzer through an NPN transistor.
// Wiring: buzzer + -> 5V; buzzer - -> PN2222A collector; emitter -> GND;
//         D8 -> 1 kOhm -> base

const int BUZZ = 8;

void beep(int ms) {
  digitalWrite(BUZZ, HIGH);
  delay(ms);
  digitalWrite(BUZZ, LOW);
}

void setup() {
  pinMode(BUZZ, OUTPUT);
}

void loop() {
  beep(100); delay(100);
  beep(100); delay(800);
}
