// Sustained-noise alert: learns the quiet level, then warns when noise stays above it.
// Wiring: sound sensor A -> A0, VCC -> 5V, GND -> GND_1
//         LED anode through 220 Ohm -> D8, cathode -> GND_2
//         passive buzzer + -> D9, - -> GND_2
//         mute button one leg -> D2, diagonal leg -> GND_2 (INPUT_PULLUP, press reads LOW)

const int SOUND_PIN = A0;
const int LED_PIN = 8;
const int BUZZER_PIN = 9;
const int MUTE_PIN = 2;

const unsigned long WINDOW_MS = 250;          // one level reading covers this long
const unsigned long CALIBRATE_MS = 4000;      // keep the room quiet during this time
const int ALERT_MARGIN = 40;                  // ADC counts above the quiet level that count as loud
const int LOUD_WINDOWS_TO_ALARM = 12;         // 12 x 250 ms = 3 seconds of noise
const int QUIET_WINDOWS_TO_STOP = 40;         // 40 x 250 ms = 10 seconds of quiet
const unsigned long MUTE_MS = 60000UL;        // a mute press silences the alarm for a minute
const unsigned long DEBOUNCE_MS = 30;

int baseline = 0;
int loudRun = 0;
int quietRun = 0;
bool alarm = false;
bool ledOn = false;
unsigned long muteUntil = 0;

bool lastRaw = false;
bool stable = false;
unsigned long changedAt = 0;

// The average of the analog level over one window. The module gives a level, not a waveform.
int soundLevel() {
  long total = 0;
  long count = 0;
  unsigned long start = millis();
  while (millis() - start < WINDOW_MS) {
    total += analogRead(SOUND_PIN);
    count++;
  }
  return (int)(total / count);
}

// True on the press edge of the mute button, after a debounce.
bool mutePressed() {
  bool raw = (digitalRead(MUTE_PIN) == LOW);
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
  pinMode(LED_PIN, OUTPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(MUTE_PIN, INPUT_PULLUP);
  Serial.begin(9600);

  Serial.println("Calibrating: keep the room quiet for four seconds.");
  long total = 0;
  int windows = 0;
  unsigned long start = millis();
  while (millis() - start < CALIBRATE_MS) {
    total += soundLevel();
    windows++;
  }
  baseline = (int)(total / windows);
  Serial.print("quiet level (baseline): ");
  Serial.println(baseline);
  Serial.println("Listening. Alarm when the level stays above baseline + margin for 3 s.");
}

void loop() {
  unsigned long now = millis();

  if (mutePressed()) {
    muteUntil = now + MUTE_MS;
    if (alarm) {
      alarm = false;
      noTone(BUZZER_PIN);
      digitalWrite(LED_PIN, LOW);
      Serial.println("muted for one minute");
    }
  }

  int level = soundLevel();
  bool loud = (level > baseline + ALERT_MARGIN);
  if (loud) {
    loudRun++;
    quietRun = 0;
  } else {
    quietRun++;
    loudRun = 0;
  }

  if (!alarm && loudRun >= LOUD_WINDOWS_TO_ALARM && millis() >= muteUntil) {
    alarm = true;
    Serial.println("ALARM: sustained noise");
    tone(BUZZER_PIN, 2200);
  }
  if (alarm && quietRun >= QUIET_WINDOWS_TO_STOP) {
    alarm = false;
    noTone(BUZZER_PIN);
    digitalWrite(LED_PIN, LOW);
    Serial.println("quiet again: alarm reset");
  }

  // While the alarm is on, the LED blinks once per window.
  if (alarm) {
    ledOn = !ledOn;
    digitalWrite(LED_PIN, ledOn ? HIGH : LOW);
  }
}
