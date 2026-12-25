// Touch lamp: a bare wire on GPIO32 (touch T9) is the pad. Each new touch toggles the LED on GPIO25.
// Wiring: LED anode to GPIO25 through 220 Ohm, cathode to GND. Pad: bare end of a jumper wire on GPIO32.
// touchRead() returns a number that drops when a finger comes near, so we compare it with a baseline.

const int TOUCH_PIN = 32;    // touch T9
const int LAMP_PIN = 25;

int baseline = 0;
bool lampOn = false;
bool wasTouched = false;

void setup() {
  Serial.begin(115200);
  pinMode(LAMP_PIN, OUTPUT);
  digitalWrite(LAMP_PIN, LOW);

  long sum = 0;
  for (int i = 0; i < 50; i++) {
    sum += touchRead(TOUCH_PIN);
    delay(10);
  }
  baseline = sum / 50;
  Serial.printf("baseline %d (keep off the pad during start-up)\n", baseline);
}

void loop() {
  int v = touchRead(TOUCH_PIN);
  bool touched = v < baseline * 0.7;     // a touch pulls the reading well below the baseline

  if (touched && !wasTouched) {          // act once, at the moment the touch starts
    lampOn = !lampOn;
    digitalWrite(LAMP_PIN, lampOn ? HIGH : LOW);
  }
  wasTouched = touched;

  Serial.printf("touch %3d  %s\n", v, lampOn ? "lamp on" : "lamp off");
  delay(50);
}
