// Clap to switch: a sudden jump in the sound signal toggles the LED.
// Wiring: sound sensor A -> A0, VCC -> 5V, GND -> GND_1
//         LED anode -> 220 Ohm -> D9, cathode -> GND_2
// Libraries: none

const int SOUND_PIN = A0;
const int LED_PIN = 9;
const int CLAP_SWING = 60;       // counts: how far the signal must jump in 30 ms (tune this)

bool ledOn = false;
unsigned long lastToggle = 0;

int swing() {                    // biggest change in the signal over 30 ms
  int lo = 1023;
  int hi = 0;
  unsigned long t0 = millis();
  while (millis() - t0 < 30) {
    int v = analogRead(SOUND_PIN);
    if (v < lo) lo = v;
    if (v > hi) hi = v;
  }
  return hi - lo;
}

void setup() {
  pinMode(LED_PIN, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  int s = swing();
  if (s > CLAP_SWING && millis() - lastToggle > 400) {   // 400 ms: skip the rest of the same clap
    ledOn = !ledOn;
    digitalWrite(LED_PIN, ledOn ? HIGH : LOW);
    lastToggle = millis();
    Serial.print("clap, swing ");
    Serial.println(s);
  }
}
