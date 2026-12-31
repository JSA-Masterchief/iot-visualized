// Read the SEN-BUMP01 bump (crash) switch on pin 2, as in Joy-IT's Arduino example.
// HIGH = switch not pressed, LOW = pressed (and the red LED on the board lights).
const int SWITCH_PIN = 2;

void setup() {
  pinMode(SWITCH_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  if (digitalRead(SWITCH_PIN) == LOW) {
    Serial.println("Switch is pressed!");
  } else {
    Serial.println("Switch is not pressed!");
  }
  delay(1000);
}
