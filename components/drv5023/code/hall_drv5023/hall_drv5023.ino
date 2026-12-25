// Count magnet passes on pin 2. The output is open drain and LOW when the magnet is close.
// Wiring: VCC -> 5 V, GND -> GND, OUT -> pin 2. The internal pull-up below is enough for a short wire; for a long wire add a 10 kOhm pull-up from OUT to 5 V.

const int HALL_OUT = 2;
int passes = 0;
bool wasLow = false;

void setup() {
  pinMode(HALL_OUT, INPUT_PULLUP);  // weak internal pull-up; use the external 10 kOhm for a long wire
  Serial.begin(9600);
}

void loop() {
  bool isLow = digitalRead(HALL_OUT) == LOW;
  if (isLow && !wasLow) {
    passes++;
    Serial.print("magnet passes: ");
    Serial.println(passes);
  }
  wasLow = isLow;
  delay(5);
}
