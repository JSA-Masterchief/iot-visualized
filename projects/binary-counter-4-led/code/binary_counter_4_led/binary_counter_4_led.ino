// Binary counter on four LEDs, 0 to 15.
// Wiring: LEDs anode through 220 Ohm to D8 (1s), D9 (2s), D10 (4s), D11 (8s); cathodes to GND_1
//         count button one leg -> D2, diagonal leg -> GND_2 (INPUT_PULLUP, press reads LOW)
//         reset button one leg -> D3, diagonal leg -> GND_2

const int BIT_PIN[4] = {8, 9, 10, 11};     // bit 0 (1s) first
const int COUNT_PIN = 2;
const int RESET_PIN = 3;
const unsigned long DEBOUNCE_MS = 30;

int value = 0;

// True on the press edge of a button, after a debounce.
// Each button has its own state, so the same helper works for both.
bool pressed(int pin, bool &lastRaw, bool &stable, unsigned long &changedAt) {
  bool raw = (digitalRead(pin) == LOW);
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

bool countLast = false;
bool countStable = false;
unsigned long countChanged = 0;
bool resetLast = false;
bool resetStable = false;
unsigned long resetChanged = 0;

void showValue() {
  for (int bit = 0; bit < 4; bit++) {
    digitalWrite(BIT_PIN[bit], (value >> bit) & 1 ? HIGH : LOW);
  }
  Serial.print(value);
  Serial.print(" = ");
  for (int bit = 3; bit >= 0; bit--) {
    Serial.print((value >> bit) & 1);
  }
  Serial.println();
}

void setup() {
  for (int bit = 0; bit < 4; bit++) {
    pinMode(BIT_PIN[bit], OUTPUT);
  }
  pinMode(COUNT_PIN, INPUT_PULLUP);
  pinMode(RESET_PIN, INPUT_PULLUP);
  Serial.begin(9600);
  showValue();
}

void loop() {
  if (pressed(COUNT_PIN, countLast, countStable, countChanged)) {
    value = (value + 1) % 16;
    showValue();
  }
  if (pressed(RESET_PIN, resetLast, resetStable, resetChanged)) {
    value = 0;
    showValue();
  }
}
