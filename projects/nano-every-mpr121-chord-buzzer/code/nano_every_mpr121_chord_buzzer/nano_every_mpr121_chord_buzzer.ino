// Touch notes: an MPR121 with three electrodes (E0, E1, E2) plays three notes.
// The lowest-numbered touched pad plays. D4 is the buzzer, D5 blinks on each touch.
#include <Wire.h>
#include <Adafruit_MPR121.h>

Adafruit_MPR121 cap = Adafruit_MPR121();
const byte BUZZ_PIN = 4;
const byte LED_PIN = 5;
const int NOTES[3] = {262, 330, 392};     // C4, E4, G4
uint16_t lastTouched = 0;
int playing = -1;

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  if (!cap.begin(0x5A)) {
    Serial.println("MPR121 not found");
    while (true) delay(100);
  }
}

void loop() {
  uint16_t touched = cap.touched();
  int first = -1;
  for (byte i = 0; i < 3; i++) {
    if (touched & (1 << i)) {
      first = i;
      break;
    }
  }

  if (first >= 0 && (touched & (1 << first)) && !(lastTouched & (1 << first))) {
    Serial.print("pad E");
    Serial.println(first);
    digitalWrite(LED_PIN, HIGH);
  }
  if (first >= 0) {
    if (playing != first) {
      tone(BUZZ_PIN, NOTES[first]);
      playing = first;
    }
  } else {
    noTone(BUZZ_PIN);
    playing = -1;
    digitalWrite(LED_PIN, LOW);
  }
  lastTouched = touched;
  delay(20);
}
