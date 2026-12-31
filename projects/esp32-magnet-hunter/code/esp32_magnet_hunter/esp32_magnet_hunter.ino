// Magnet hunter: hot and cold with a linear Hall sensor on an ESP32.
// Wiring: Hall sensor VCC -> 3V3, GND -> GND, SIG -> GPIO34 (ADC1, input only)
//         start button one leg -> GPIO32, other leg -> GND (INPUT_PULLUP, press reads LOW)
//         passive buzzer + -> GPIO25, - -> GND
//         LED anode through 220 Ohm -> GPIO26, cathode -> GND

const int HALL_PIN = 34;
const int START_PIN = 32;
const int BUZZER_PIN = 25;
const int LAMP_PIN = 26;

const int FOUND_COUNTS = 600;          // how far the reading must move from the baseline to count as found
const unsigned long CAL_MS = 2000;     // keep the magnet far away while the baseline is measured
const unsigned long DEBOUNCE_MS = 30;
const unsigned long CLICK_MS = 40;

enum HuntState { ROUND_IDLE, ROUND_CALIBRATING, ROUND_HUNTING, ROUND_FOUND };
HuntState huntState = ROUND_IDLE;

long calSum = 0;
long calCount = 0;
unsigned long calStart = 0;
int baseline = 0;
unsigned long huntStart = 0;
unsigned long nextClickAt = 0;
bool lampOn = false;
int strength = 0;

bool lastRaw = false;
bool stable = false;
unsigned long changedAt = 0;

// True on the press edge of the start button, after a debounce.
bool startPressed(unsigned long now) {
  bool raw = (digitalRead(START_PIN) == LOW);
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

// The distance from the baseline, in ADC counts (always positive, either magnet pole).
int fieldStrength() {
  int raw = analogRead(HALL_PIN);
  int diff = raw - baseline;
  return diff < 0 ? -diff : diff;
}

// Time between clicks: far away is slow, close is fast.
unsigned long clickPeriod(int s) {
  if (s >= FOUND_COUNTS) {
    return 100;
  }
  return map(s, 0, FOUND_COUNTS, 900, 100);
}

const char* heatWord(int s) {
  if (s < FOUND_COUNTS / 4) return "cold";
  if (s < FOUND_COUNTS / 2) return "warm";
  if (s < (FOUND_COUNTS * 3) / 4) return "hot";
  return "very hot";
}

void setup() {
  pinMode(START_PIN, INPUT_PULLUP);
  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(LAMP_PIN, OUTPUT);
  analogReadResolution(12);
  Serial.begin(115200);
  Serial.println("Press start to hide a new magnet. Keep it far away while the baseline is taken.");
}

void loop() {
  unsigned long now = millis();

  if (startPressed(now)) {
    huntState = ROUND_CALIBRATING;
    calStart = now;
    calSum = 0;
    calCount = 0;
    Serial.println("calibrating: keep the magnet away for two seconds");
  }

  if (huntState == ROUND_CALIBRATING) {
    calSum += analogRead(HALL_PIN);
    calCount++;
    if (now - calStart >= CAL_MS) {
      baseline = (int)(calSum / calCount);
      huntStart = now;
      nextClickAt = now;
      huntState = ROUND_HUNTING;
      Serial.print("baseline ");
      Serial.print(baseline);
      Serial.println(" counts. Hunt!");
    }
    delay(5);
  } else if (huntState == ROUND_HUNTING) {
    strength = fieldStrength();
    if (strength >= FOUND_COUNTS) {
      huntState = ROUND_FOUND;
      digitalWrite(LAMP_PIN, HIGH);
      tone(BUZZER_PIN, 2600, 600);
      Serial.print("found it in ");
      Serial.print((now - huntStart) / 1000);
      Serial.println(" s. Press start to play again.");
      return;
    }
    if (now >= nextClickAt) {
      tone(BUZZER_PIN, 1800, CLICK_MS);
      lampOn = !lampOn;
      digitalWrite(LAMP_PIN, lampOn ? HIGH : LOW);
      nextClickAt = now + clickPeriod(strength);
      Serial.print("strength ");
      Serial.print(strength);
      Serial.print("  ");
      Serial.println(heatWord(strength));
    }
  } else if (huntState == ROUND_FOUND) {
    // Stay quiet until the next round starts.
  } else {
    digitalWrite(LAMP_PIN, LOW);
  }
}
