// Servo pulse tester: a knob sets the pulse width, the Nano prints it.
// Wiring: knob CCW -> GND_1, wiper -> A0, CW -> 5V
//         SG90 brown -> GND_2, red -> 5V, orange -> D9
//         mark button one leg -> D2, diagonal leg -> GND_2 (INPUT_PULLUP, press reads LOW)

#include <Servo.h>

const int KNOB_PIN = A0;
const int SERVO_PIN = 9;
const int BUTTON_PIN = 2;
const int MIN_US = 600;            // a safe start for most hobby servos; widen only if needed
const int MAX_US = 2400;
const int MAX_MARKS = 4;
const unsigned long DEBOUNCE_MS = 30;
const unsigned long CLEAR_MS = 2000;
const unsigned long PRINT_EVERY_MS = 300;

Servo servo;
int currentUs = 1500;
int lastPrintedUs = -100;
unsigned long lastPrint = 0;

int marks[MAX_MARKS];
int markCount = 0;

bool lastRaw = false;
bool stable = false;
unsigned long changedAt = 0;
unsigned long pressStart = 0;
bool clearedThisPress = false;

void printReading() {
  // The angle is only a guess: the true angle for a pulse depends on the servo.
  long angle = map(currentUs, MIN_US, MAX_US, 0, 180);
  Serial.print("pulse ");
  Serial.print(currentUs);
  Serial.print(" us   about ");
  Serial.print(angle);
  Serial.println(" deg (not calibrated)");
}

void handleButton(unsigned long now) {
  bool raw = (digitalRead(BUTTON_PIN) == LOW);
  if (raw != lastRaw) {
    lastRaw = raw;
    changedAt = now;
  }
  if (now - changedAt >= DEBOUNCE_MS && raw != stable) {
    stable = raw;
    if (stable) {
      pressStart = now;
      clearedThisPress = false;
    } else if (!clearedThisPress && now - pressStart < CLEAR_MS) {
      // A short press: store this pulse as a mark.
      if (markCount < MAX_MARKS) {
        marks[markCount++] = currentUs;
        Serial.print("mark ");
        Serial.print(markCount);
        Serial.print(": ");
        Serial.print(currentUs);
        Serial.println(" us");
      } else {
        Serial.println("all four marks are used: hold the button for 2 s to clear them");
      }
    }
  }
  // Holding the button for two seconds clears the marks.
  if (stable && !clearedThisPress && now - pressStart >= CLEAR_MS) {
    clearedThisPress = true;
    markCount = 0;
    Serial.println("marks cleared");
  }
}

void setup() {
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  servo.attach(SERVO_PIN);
  Serial.begin(9600);
  Serial.println("Servo pulse tester. Turn the knob, press to mark.");
}

void loop() {
  unsigned long now = millis();

  int raw = analogRead(KNOB_PIN);
  currentUs = map(raw, 0, 1023, MIN_US, MAX_US);
  servo.writeMicroseconds(currentUs);

  if (now - lastPrint >= PRINT_EVERY_MS && abs(currentUs - lastPrintedUs) >= 10) {
    lastPrint = now;
    lastPrintedUs = currentUs;
    printReading();
  }

  handleButton(now);
}
