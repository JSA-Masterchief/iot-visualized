// Knock-code lock on a Raspberry Pi Pico (arduino-pico core).
// Piezo vibration sensor on GP27 (ADC), buzzer GP15, LED GP14, arm button GP16 to GND.

const int PIN_KNOCK = 27;
const int PIN_BUZZ = 15;
const int PIN_LED_OUT = 14;
const int PIN_ARM = 16;

const int KNOCK_DELTA = 120;          // rise above the resting level that counts as a knock (ADC counts)
const unsigned long DEBOUNCE_MS = 80;
const unsigned long WINDOW_MS = 2000; // time allowed for the whole pattern
const unsigned long UNLOCK_MS = 5000;

// The secret: knock 1 and knock 2 close together, then a pause, then knock 3.
const unsigned long GAP_QUICK_MS = 250;
const unsigned long GAP_PAUSE_MS = 800;
const unsigned long TOLERANCE_MS = 150;

int restLevel = 0;
bool armed = false;
bool lastArm = HIGH;
bool lastAbove = false;
unsigned long lastKnockMs = 0;
unsigned long knockTimes[3];
int knocks = 0;
unsigned long unlockedUntil = 0;
unsigned long lastBlinkMs = 0;
bool blinkOn = false;

void setup() {
  pinMode(PIN_BUZZ, OUTPUT);
  pinMode(PIN_LED_OUT, OUTPUT);
  pinMode(PIN_ARM, INPUT_PULLUP);
  digitalWrite(PIN_BUZZ, LOW);
  digitalWrite(PIN_LED_OUT, LOW);
  Serial.begin(115200);

  // measure the resting level of the sensor for a moment
  long sum = 0;
  for (int i = 0; i < 200; i++) {
    sum += analogRead(PIN_KNOCK);
    delay(2);
  }
  restLevel = sum / 200;
  Serial.print("rest level ");
  Serial.println(restLevel);
}

void buzz(int ms) {
  digitalWrite(PIN_BUZZ, HIGH);
  delay(ms);
  digitalWrite(PIN_BUZZ, LOW);
}

void checkArmButton() {
  bool now = digitalRead(PIN_ARM);
  if (lastArm == HIGH && now == LOW) {
    armed = !armed;
    knocks = 0;
    Serial.println(armed ? "armed" : "disarmed");
  }
  lastArm = now;
}

bool patternMatches() {
  unsigned long gap1 = knockTimes[1] - knockTimes[0];
  unsigned long gap2 = knockTimes[2] - knockTimes[1];
  bool first = (gap1 > GAP_QUICK_MS - TOLERANCE_MS) && (gap1 < GAP_QUICK_MS + TOLERANCE_MS);
  bool second = (gap2 > GAP_PAUSE_MS - TOLERANCE_MS) && (gap2 < GAP_PAUSE_MS + TOLERANCE_MS);
  return first && second;
}

void listenForKnocks() {
  int level = analogRead(PIN_KNOCK);
  bool above = level > restLevel + KNOCK_DELTA;
  unsigned long now = millis();

  if (above && !lastAbove && now - lastKnockMs > DEBOUNCE_MS) {
    lastKnockMs = now;
    Serial.print("knock, strength ");
    Serial.println(level - restLevel);

    if (knocks == 0 || now - knockTimes[0] > WINDOW_MS) {
      knocks = 0;                           // a new pattern starts with this knock
      knockTimes[0] = now;
      knocks = 1;
    } else if (knocks < 3) {
      knockTimes[knocks] = now;
      knocks++;
    }

    if (knocks == 3) {
      knocks = 0;
      if (patternMatches()) {
        Serial.println("pattern OK: unlocked");
        unlockedUntil = now + UNLOCK_MS;
      } else {
        Serial.println("wrong pattern");
        buzz(500);
      }
    }
  }
  lastAbove = above;
}

void drawLed() {
  unsigned long now = millis();
  if (now < unlockedUntil) {
    digitalWrite(PIN_LED_OUT, HIGH);
  } else if (armed) {
    if (now - lastBlinkMs > 400) {
      lastBlinkMs = now;
      blinkOn = !blinkOn;
    }
    digitalWrite(PIN_LED_OUT, blinkOn ? HIGH : LOW);
  } else {
    digitalWrite(PIN_LED_OUT, LOW);
  }
}

void loop() {
  checkArmButton();
  if (armed) {
    listenForKnocks();
  }
  drawLed();
  delay(2);
}
