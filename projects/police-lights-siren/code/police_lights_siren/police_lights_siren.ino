// Police lights and siren: press to start and stop.
// Wiring: LEFT LED on D2, RIGHT LED on D3 (each through 220 Ohm, cathodes to GND_1)
//         button on D4 (other leg GND_2); buzzer SIG -> D6, VCC -> 5V, GND -> GND_3

const int LEFT_LED = 2;
const int RIGHT_LED = 3;
const int BUTTON = 4;
const int BEEP = 6;
const unsigned long FLASH_MS = 150;
const unsigned long SWEEP_MS = 40;
bool siren = false;

void setup() {
  pinMode(LEFT_LED, OUTPUT);
  pinMode(RIGHT_LED, OUTPUT);
  pinMode(BUTTON, INPUT_PULLUP);
}

void loop() {
  if (digitalRead(BUTTON) == LOW) {
    delay(30);
    siren = !siren;
    while (digitalRead(BUTTON) == LOW) delay(10);
    if (!siren) {
      digitalWrite(LEFT_LED, LOW);
      digitalWrite(RIGHT_LED, LOW);
      noTone(BEEP);
    }
  }
  if (!siren) return;

  // flash the lights in turn, with the siren sweeping during each flash
  for (int side = 0; side < 2 && siren; side++) {
    digitalWrite(LEFT_LED, side == 0);
    digitalWrite(RIGHT_LED, side == 1);
    unsigned long start = millis();
    while (millis() - start < FLASH_MS) {
      unsigned long t = (millis() - start) % (2 * SWEEP_MS);
      int hz = (t < SWEEP_MS) ? map(t, 0, SWEEP_MS, 600, 1400) : map(t, SWEEP_MS, 2 * SWEEP_MS, 1400, 600);
      tone(BEEP, hz);
      delay(5);
    }
  }
}
