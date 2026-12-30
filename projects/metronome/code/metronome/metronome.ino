// Metronome: the pot sets 40 to 200 beats per minute. The button starts and stops it.
// Wiring: pot CCW -> GND_1, wiper -> A0, CW -> 5V; start button on D2 (other leg GND_1)
//         flash LED anode -> 220 Ohm -> D3, cathode -> GND_2
//         buzzer SIG -> D6, VCC -> 5V, GND -> GND_3

const int TEMPO = A0;
const int START = 2;
const int FLASH = 3;
const int BEEP = 6;
bool running = false;
unsigned long lastBeat = 0;

void setup() {
  pinMode(START, INPUT_PULLUP);
  pinMode(FLASH, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  if (digitalRead(START) == LOW) {
    delay(30);
    running = !running;
    while (digitalRead(START) == LOW) delay(5);
    lastBeat = 0;
    if (!running) noTone(BEEP);
  }

  int bpm = map(analogRead(TEMPO), 0, 1023, 40, 200);
  unsigned long interval = 60000UL / bpm;

  if (running && millis() - lastBeat >= interval) {
    lastBeat = millis();
    digitalWrite(FLASH, HIGH);
    tone(BEEP, 1500, 40);
    Serial.println(bpm);
  }
  if (millis() - lastBeat > 60) digitalWrite(FLASH, LOW);
}
