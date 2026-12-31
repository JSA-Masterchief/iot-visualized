// Rotary dial drives a 28BYJ-48 stepper through a ULN2003. Each encoder click moves
// HALF_STEPS_PER_CLICK half-steps. The knob's press sets the zero position. D12 is on while it moves.
const byte ENC_A = 2;
const byte ENC_B = 3;
const byte ENC_SW = 4;
const byte COIL[4] = {8, 9, 10, 11};     // IN1 to IN4
const byte MOVE_LED = 12;
const int HALF_STEPS_PER_CLICK = 8;
const int STEP_DELAY_MS = 2;

// 8-phase half-step sequence.
const byte PHASE[8][4] = {
  {1, 0, 0, 0}, {1, 1, 0, 0}, {0, 1, 0, 0}, {0, 1, 1, 0},
  {0, 0, 1, 0}, {0, 0, 1, 1}, {0, 0, 0, 1}, {1, 0, 0, 1},
};
long position = 0;               // half-steps from zero
int phase = 0;
int lastA = HIGH;
int lastSw = HIGH;

void stepTo(long target) {
  digitalWrite(MOVE_LED, HIGH);
  while (position != target) {
    if (target > position) {
      phase = (phase + 1) % 8;
      position++;
    } else {
      phase = (phase + 7) % 8;
      position--;
    }
    for (byte i = 0; i < 4; i++) digitalWrite(COIL[i], PHASE[phase][i]);
    delay(STEP_DELAY_MS);
  }
  digitalWrite(MOVE_LED, LOW);
}

void setup() {
  pinMode(ENC_A, INPUT_PULLUP);
  pinMode(ENC_B, INPUT_PULLUP);
  pinMode(ENC_SW, INPUT_PULLUP);
  for (byte i = 0; i < 4; i++) pinMode(COIL[i], OUTPUT);
  pinMode(MOVE_LED, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  int a = digitalRead(ENC_A);
  if (lastA == HIGH && a == LOW) {
    long target = position + ((digitalRead(ENC_B) == HIGH) ? HALF_STEPS_PER_CLICK : -HALF_STEPS_PER_CLICK);
    stepTo(target);
    Serial.println(position);
  }
  lastA = a;

  int s = digitalRead(ENC_SW);
  if (lastSw == HIGH && s == LOW) {
    position = 0;
    Serial.println("zero");
    delay(200);
  }
  lastSw = s;
}
