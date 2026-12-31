// Torch with four modes: steady, breathing, strobe, SOS, then off.
// Wiring: mode button one leg -> D2, diagonal leg -> GND_1 (INPUT_PULLUP, press reads LOW)
//         knob CCW -> GND_2, wiper -> A0, CW -> 5V
//         LED anode through 220 Ohm -> D9 (PWM), cathode -> GND_1

const int BUTTON_PIN = 2;
const int KNOB_PIN = A0;
const int LED_PIN = 9;
const unsigned long DEBOUNCE_MS = 30;
const unsigned long UNIT_MS = 150;       // one dot, or one gap, in the SOS pattern

// SOS as alternating on and off lengths, in units. Even entries are light, odd are dark.
// S = 1 1 1 (dots), letter gap 3; O = 3 3 3 (dashes), letter gap 3; S again, then a word gap of 7.
const int SOS_LENGTH = 18;
const int sos[SOS_LENGTH] = {1, 1, 1, 1, 1, 3, 3, 1, 3, 1, 3, 3, 1, 1, 1, 1, 1, 7};

const char* MODE_NAMES[5] = {"steady", "breathing", "strobe", "SOS", "off"};
int mode = 0;

bool lastRaw = HIGH;
bool stableState = HIGH;
unsigned long changedAt = 0;

int sosIndex = 0;
unsigned long sosNextAt = 0;

// True on the press edge of the mode button, after a debounce.
bool modePressed() {
  bool raw = digitalRead(BUTTON_PIN);
  unsigned long now = millis();
  if (raw != lastRaw) {
    lastRaw = raw;
    changedAt = now;
  }
  if (now - changedAt >= DEBOUNCE_MS && raw != stableState) {
    stableState = raw;
    return raw == LOW;
  }
  return false;
}

// Brightness from the knob: 0 to 255.
int brightnessFromKnob() {
  int raw = analogRead(KNOB_PIN);        // 0..1023
  return map(raw, 0, 1023, 0, 255);
}

void startMode(int next) {
  mode = next;
  sosIndex = SOS_LENGTH - 1;      // the first step of the pattern starts on the next update
  sosNextAt = millis();
  Serial.print("mode: ");
  Serial.println(MODE_NAMES[mode]);
}

void updateLight(unsigned long now) {
  int level = brightnessFromKnob();
  int out = 0;

  if (mode == 0) {                                  // steady
    out = level;
  } else if (mode == 1) {                           // breathing: a 2 s triangle wave
    unsigned long t = now % 2000UL;
    unsigned long shape = (t < 1000UL) ? t : (2000UL - t);   // 0..1000
    out = (int)((long)level * shape / 1000L);
  } else if (mode == 2) {                           // strobe: about 15 flashes a second
    out = ((now % 66UL) < 30UL) ? level : 0;
  } else if (mode == 3) {                           // SOS, one step at a time
    if (now >= sosNextAt) {
      sosIndex = (sosIndex + 1) % SOS_LENGTH;
      sosNextAt = now + sos[sosIndex] * UNIT_MS;
    }
    out = (sosIndex % 2 == 0) ? level : 0;
  } else {                                          // off
    out = 0;
  }
  analogWrite(LED_PIN, out);
}

void setup() {
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  pinMode(LED_PIN, OUTPUT);
  Serial.begin(9600);
  startMode(0);
}

void loop() {
  unsigned long now = millis();
  if (modePressed()) {
    startMode((mode + 1) % 5);
  }
  updateLight(now);
}
