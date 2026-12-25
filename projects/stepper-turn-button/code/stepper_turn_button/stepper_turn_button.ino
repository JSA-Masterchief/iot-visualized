// A 28BYJ-48 turns one way; a push button reverses it.
// Wiring: ULN2003 IN1..IN4 -> D8..D11, E -> GND_1, COM -> 5V; motor wires to OUT1..OUT4; red -> 5V
//         button: leg 1a -> D2, diagonal leg 2b -> GND_2
// Libraries: Stepper (ships with the Arduino IDE)

#include <Stepper.h>

const int BUTTON_PIN = 2;
const int STEPS_PER_REV = 2048;                 // full steps for this motor, nominal
Stepper motor(STEPS_PER_REV, 8, 10, 9, 11);     // IN1, IN3, IN2, IN4 order

int direction = 1;                              // +1 forward, -1 reverse
bool lastButton = HIGH;

void setup() {
  pinMode(BUTTON_PIN, INPUT_PULLUP);            // pressed reads LOW
  motor.setSpeed(10);                           // RPM
  Serial.begin(9600);
}

void loop() {
  bool button = digitalRead(BUTTON_PIN);
  if (lastButton == HIGH && button == LOW) {    // a new press
    direction = -direction;
    Serial.println(direction > 0 ? "forward" : "reverse");
    delay(30);                                  // debounce
  }
  lastButton = button;
  motor.step(direction * 16);                   // short moves keep the button responsive
}
