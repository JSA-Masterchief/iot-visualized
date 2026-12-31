// Bottle empty reminder with a non-contact liquid sensor clipped to the outside of the bottle.
// Wiring: liquid sensor VCC -> 5V, GND -> GND_1, OUT -> D2
//         LED anode through 220 Ohm -> D8, cathode -> GND_2
//         passive buzzer + -> D9, - -> GND_2

const int SENSOR_PIN = 2;
const int LAMP_PIN = 8;
const int BUZZER_PIN = 9;

// The OUT level when liquid is at the sensor. The datasheet does not say, so test and change this.
const int FULL_LEVEL = HIGH;
const unsigned long STABLE_MS = 3000;          // the state must hold this long before we act
const unsigned long BLINK_MS = 500;
const unsigned long CHIRP_EVERY_MS = 30000UL;

bool empty = false;                 // the state the code has accepted
bool candidateEmpty = false;        // the state the pin shows right now
unsigned long candidateSince = 0;
unsigned long lastBlink = 0;
unsigned long lastChirp = 0;
bool lampOn = false;

void setup() {
  pinMode(SENSOR_PIN, INPUT);
  pinMode(LAMP_PIN, OUTPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  Serial.begin(9600);
  candidateSince = millis();
}

void loop() {
  unsigned long now = millis();

  bool nowEmpty = (digitalRead(SENSOR_PIN) != FULL_LEVEL);
  if (nowEmpty != candidateEmpty) {
    candidateEmpty = nowEmpty;
    candidateSince = now;
  }
  if (candidateEmpty != empty && now - candidateSince >= STABLE_MS) {
    empty = candidateEmpty;
    Serial.println(empty ? "EMPTY: time to top up the bottle" : "full: reminder off");
    if (empty) {
      lastChirp = now;
    } else {
      digitalWrite(LAMP_PIN, LOW);
    }
  }

  if (empty) {
    if (now - lastBlink >= BLINK_MS) {
      lastBlink = now;
      lampOn = !lampOn;
      digitalWrite(LAMP_PIN, lampOn ? HIGH : LOW);
    }
    if (now - lastChirp >= CHIRP_EVERY_MS) {
      lastChirp = now;
      tone(BUZZER_PIN, 2600, 120);
    }
  }
}
