// Read the SEN0235 EC11 encoder: phase A on D2, phase B on D3, button C on D4.
// Each change of phase A is printed with the phase B level, which gives the direction.
// The wiki gives no pull-up information, so the pins are set to INPUT_PULLUP here.
const int PIN_A = 2;
const int PIN_B = 3;
const int PIN_C = 4;

int lastA = HIGH;

void setup() {
  pinMode(PIN_A, INPUT_PULLUP);
  pinMode(PIN_B, INPUT_PULLUP);
  pinMode(PIN_C, INPUT_PULLUP);
  Serial.begin(9600);
  lastA = digitalRead(PIN_A);
}

void loop() {
  int a = digitalRead(PIN_A);
  if (a != lastA) {
    int b = digitalRead(PIN_B);
    Serial.println(b != a ? "clockwise step" : "counter-clockwise step");
    lastA = a;
  }
  if (digitalRead(PIN_C) == LOW) {
    Serial.println("button down");
    delay(200);
  }
}
