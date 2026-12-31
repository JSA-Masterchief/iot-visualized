// Touch dimmer on an ESP32-S2: a jumper wire on GPIO7 is the touch pad.
// Each touch steps the LED on GPIO5 through four brightness levels.
// Wiring: LED anode to GPIO5 through 220 Ohm, cathode to GND.
const int LED_PIN = 5;
const int TOUCH_PIN = 7;
const float TOUCH_RATIO = 0.80;   // a touch lowers the reading below 80 % of the idle value
const int LEVELS[4] = {0, 80, 160, 255};

int idleValue = 0;
int level = 0;
bool wasTouched = false;

void setup() {
  Serial.begin(115200);
  ledcAttach(LED_PIN, 5000, 8);
  ledcWrite(LED_PIN, 0);
  long sum = 0;
  for (int i = 0; i < 20; i++) {    // average the idle reading while nothing touches the wire
    sum += touchRead(TOUCH_PIN);
    delay(10);
  }
  idleValue = sum / 20;
  Serial.print("idle touch reading: ");
  Serial.println(idleValue);
}

void loop() {
  int reading = touchRead(TOUCH_PIN);
  bool touched = reading < idleValue * TOUCH_RATIO;
  if (touched && !wasTouched) {      // act once per touch
    level = (level + 1) % 4;
    ledcWrite(LED_PIN, LEVELS[level]);
    Serial.println("TOUCH");
  }
  wasTouched = touched;
  delay(30);
}
