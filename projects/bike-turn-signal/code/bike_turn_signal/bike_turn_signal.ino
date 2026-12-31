// Bike turn signal: left and right chasing arrows, plus a hazard flash.
// Wiring: left button -> D2, right button -> D3, hazard button -> D4
//         each button's other leg to GND_1 (INPUT_PULLUP, press reads LOW)
//         left arrow: l1 (outer) -> 220 Ohm -> D8, l2 (inner) -> 220 Ohm -> D9
//         right arrow: r1 (inner) -> 220 Ohm -> D10, r2 (outer) -> 220 Ohm -> D11
//         all LED cathodes -> GND_2

const int LEFT_BUTTON = 2;
const int RIGHT_BUTTON = 3;
const int HAZARD_BUTTON = 4;
const int L1 = 8;     // left arrow, outer LED
const int L2 = 9;     // left arrow, inner LED
const int R1 = 10;    // right arrow, inner LED
const int R2 = 11;    // right arrow, outer LED

const unsigned long STEP_MS = 350;             // time per step of the pattern
const unsigned long SELF_CANCEL_MS = 10000UL;  // an arrow turns itself off after this
const unsigned long DEBOUNCE_MS = 30;

enum Signal { SIG_OFF, SIG_LEFT, SIG_RIGHT, SIG_HAZARD };
Signal mode = SIG_OFF;
unsigned long modeStart = 0;
unsigned long lastStep = 0;
int step = 0;                 // 0, 1, 2 then back to 0

bool lastRaw[3];
bool stableState[3];
unsigned long changedAt[3];
const int BUTTON_PIN[3] = {LEFT_BUTTON, RIGHT_BUTTON, HAZARD_BUTTON};

// True on the press edge of button i, after a debounce.
bool pressedEdge(int i) {
  bool raw = (digitalRead(BUTTON_PIN[i]) == LOW);
  unsigned long now = millis();
  if (raw != lastRaw[i]) {
    lastRaw[i] = raw;
    changedAt[i] = now;
  }
  if (now - changedAt[i] >= DEBOUNCE_MS && raw != stableState[i]) {
    stableState[i] = raw;
    return raw;
  }
  return false;
}

void setMode(Signal next, unsigned long now) {
  mode = next;
  modeStart = now;
  step = 0;
  lastStep = now;
}

void writeLeds() {
  bool l1 = false;
  bool l2 = false;
  bool r1 = false;
  bool r2 = false;

  if (mode == SIG_LEFT) {
    // Step 0: outer LED. Step 1: both LEDs. Step 2: dark.
    l1 = (step == 0 || step == 1);
    l2 = (step == 1);
  } else if (mode == SIG_RIGHT) {
    // The right arrow lights from the outside in as well.
    r2 = (step == 0 || step == 1);
    r1 = (step == 1);
  } else if (mode == SIG_HAZARD) {
    l1 = l2 = r1 = r2 = (step != 2);
  }

  digitalWrite(L1, l1 ? HIGH : LOW);
  digitalWrite(L2, l2 ? HIGH : LOW);
  digitalWrite(R1, r1 ? HIGH : LOW);
  digitalWrite(R2, r2 ? HIGH : LOW);
}

void setup() {
  for (int i = 0; i < 3; i++) {
    pinMode(BUTTON_PIN[i], INPUT_PULLUP);
  }
  pinMode(L1, OUTPUT);
  pinMode(L2, OUTPUT);
  pinMode(R1, OUTPUT);
  pinMode(R2, OUTPUT);
  writeLeds();
}

void loop() {
  unsigned long now = millis();

  if (pressedEdge(0)) {
    setMode(mode == SIG_LEFT ? SIG_OFF : SIG_LEFT, now);
  }
  if (pressedEdge(1)) {
    setMode(mode == SIG_RIGHT ? SIG_OFF : SIG_RIGHT, now);
  }
  if (pressedEdge(2)) {
    setMode(mode == SIG_HAZARD ? SIG_OFF : SIG_HAZARD, now);
  }

  // Direction signals cancel themselves; hazards stay on until pressed again.
  if ((mode == SIG_LEFT || mode == SIG_RIGHT) && now - modeStart >= SELF_CANCEL_MS) {
    setMode(SIG_OFF, now);
  }

  if (mode != SIG_OFF && now - lastStep >= STEP_MS) {
    lastStep = now;
    step = (step + 1) % 3;
  }
  writeLeds();
}
