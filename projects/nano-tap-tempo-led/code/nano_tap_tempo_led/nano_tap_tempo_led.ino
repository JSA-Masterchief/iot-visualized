// Tap tempo: tap in time with music, the LED and buzzer keep the beat.
// Wiring: tap button one leg -> D2, diagonal leg -> GND_1 (INPUT_PULLUP, press reads LOW)
//         LED anode through 220 Ohm -> D9, cathode -> GND_2
//         passive buzzer + -> D8, - -> GND_2

const int TAP_PIN = 2;
const int LED_PIN = 9;
const int BUZZER_PIN = 8;
const int TAPS_TO_AVERAGE = 4;               // the tempo is the average of this many gaps
const unsigned long NEW_SEQUENCE_MS = 2000;  // a longer pause starts a fresh count
const unsigned long STOP_BEAT_MS = 8000;     // no taps for this long: the beat stops
const unsigned long FLASH_MS = 60;
const unsigned long DEBOUNCE_MS = 30;

unsigned long lastTap = 0;
unsigned long gaps[TAPS_TO_AVERAGE];
int gapCount = 0;
int gapNext = 0;
unsigned long beatMs = 0;                    // 0 = no tempo yet
unsigned long lastBeat = 0;
bool flashing = false;

bool lastRaw = false;
bool stable = false;
unsigned long changedAt = 0;

void registerTap(unsigned long now) {
  if (lastTap != 0) {
    unsigned long gap = now - lastTap;
    if (gap > NEW_SEQUENCE_MS) {
      gapCount = 0;                          // too long a pause: start again from this tap
      gapNext = 0;
    } else {
      gaps[gapNext] = gap;
      gapNext = (gapNext + 1) % TAPS_TO_AVERAGE;
      if (gapCount < TAPS_TO_AVERAGE) {
        gapCount++;
      }
      unsigned long total = 0;
      for (int i = 0; i < gapCount; i++) {
        total += gaps[i];
      }
      beatMs = total / gapCount;
      lastBeat = now;
      Serial.print("tempo ");
      Serial.print(60000UL / beatMs);
      Serial.println(" BPM");
    }
  }
  lastTap = now;
}

// True on the press edge of the tap button, after a debounce.
bool tapPressed() {
  bool raw = (digitalRead(TAP_PIN) == LOW);
  unsigned long now = millis();
  if (raw != lastRaw) {
    lastRaw = raw;
    changedAt = now;
  }
  if (now - changedAt >= DEBOUNCE_MS && raw != stable) {
    stable = raw;
    return raw;
  }
  return false;
}

void setup() {
  pinMode(TAP_PIN, INPUT_PULLUP);
  pinMode(LED_PIN, OUTPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  Serial.begin(9600);
  Serial.println("Tap twice to set a tempo.");
}

void loop() {
  unsigned long now = millis();

  if (tapPressed()) {
    registerTap(now);
  }

  bool playing = (beatMs > 0) && (lastTap != 0) && (now - lastTap <= STOP_BEAT_MS);

  if (playing && now - lastBeat >= beatMs) {
    lastBeat = now;
    flashing = true;
    tone(BUZZER_PIN, 1500, 25);
  }
  if (flashing && now - lastBeat >= FLASH_MS) {
    flashing = false;
  }
  digitalWrite(LED_PIN, (playing && flashing) ? HIGH : LOW);
}
