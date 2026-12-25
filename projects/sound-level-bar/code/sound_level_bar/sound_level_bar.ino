// Sound level on a 10-bar graph: the louder the sound, the more bars light.
// Wiring: sound sensor A -> A0, VCC -> 5V, GND -> GND_1
//         bar graph P1..P10 -> D2..D11, each through 220 Ohm; P11..P20 -> GND_1
// Libraries: none

const int SOUND_PIN = A0;
const int BAR_PIN[10] = {2, 3, 4, 5, 6, 7, 8, 9, 10, 11};

// The sensor sits between about 0.6 V and 2.6 V: about 120 to 530 counts on a 5 V Uno.
const int QUIET = 120;
const int LOUD = 400;            // set this from your own readings

void setup() {
  for (int i = 0; i < 10; i++) pinMode(BAR_PIN[i], OUTPUT);
  Serial.begin(9600);
}

void loop() {
  int peak = 0;
  unsigned long t0 = millis();
  while (millis() - t0 < 50) {   // the highest reading in 50 ms
    int v = analogRead(SOUND_PIN);
    if (v > peak) peak = v;
  }
  int level = constrain(map(peak, QUIET, LOUD, 0, 10), 0, 10);
  for (int i = 0; i < 10; i++) {
    digitalWrite(BAR_PIN[i], i < level ? HIGH : LOW);
  }
  Serial.println(peak);
}
