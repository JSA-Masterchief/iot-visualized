// Read the KY-004 button on pin 10. The module pulls the line HIGH with its own resistor and
// shorts it to GND when pressed, so LOW means pressed (Joy-IT manual, Arduino example uses pin 10).
const int BUTTON_PIN = 10;

void setup() {
  pinMode(BUTTON_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  if (digitalRead(BUTTON_PIN) == LOW) {
    Serial.println("Button pressed!");
    delay(200);
  }
}
