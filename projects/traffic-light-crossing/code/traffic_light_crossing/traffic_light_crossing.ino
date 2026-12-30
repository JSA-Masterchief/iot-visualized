// Traffic light with a pedestrian button.
// Wiring: red, amber, green anodes -> 220 Ohm -> D2, D3, D4; cathodes -> GND_1
//         walk button on D5 (other leg to GND_2); buzzer SIG -> D6, VCC -> 5V, GND -> GND_3

const int RED = 2, AMBER = 3, GREEN = 4, WALK = 5, BEEP = 6;
bool walkRequested = false;

void lights(bool r, bool a, bool g) {
  digitalWrite(RED, r);
  digitalWrite(AMBER, a);
  digitalWrite(GREEN, g);
}

// Waits for ms milliseconds, remembering any press of the walk button.
void waitAndWatch(unsigned long ms) {
  unsigned long start = millis();
  while (millis() - start < ms) {
    if (digitalRead(WALK) == LOW) walkRequested = true;
    delay(10);
  }
}

void setup() {
  pinMode(RED, OUTPUT);
  pinMode(AMBER, OUTPUT);
  pinMode(GREEN, OUTPUT);
  pinMode(WALK, INPUT_PULLUP);
  Serial.begin(9600);
}

void loop() {
  lights(false, false, true);       // cars go
  waitAndWatch(5000);
  lights(false, true, false);       // slow down
  waitAndWatch(2000);
  lights(true, false, false);       // stop
  if (walkRequested) {
    walkRequested = false;
    Serial.println("walk signal: beeping");
    for (int i = 0; i < 6; i++) {
      tone(BEEP, 2300, 200);
      delay(400);
    }
  }
  waitAndWatch(4000);
}
