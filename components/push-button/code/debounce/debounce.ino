// Count button presses, ignoring contact bounce.
// Wiring: one leg -> D2, the diagonally opposite leg -> GND (internal pull-up, no resistor)

const int BUTTON = 2;
int count = 0;
int lastStable = HIGH, lastRead = HIGH;
unsigned long changedAt = 0;

void setup() {
  pinMode(BUTTON, INPUT_PULLUP);     // reads HIGH when released, LOW when pressed
  Serial.begin(9600);
}

void loop() {
  int r = digitalRead(BUTTON);
  if (r != lastRead) { changedAt = millis(); lastRead = r; }
  if (millis() - changedAt > 25 && r != lastStable) {   // steady for 25 ms
    lastStable = r;
    if (r == LOW) {
      count++;
      Serial.print("pressed ");
      Serial.println(count);
    }
  }
}
