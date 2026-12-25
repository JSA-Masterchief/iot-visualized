// Reaction time: the LED lights after a random pause; press the button as fast as you can.
// Wiring: button leg 1a -> D2, diagonal leg 2b -> GND_1; LED anode -> 220 Ohm -> D9, cathode -> GND_2
// Libraries: none

const int BUTTON_PIN = 2;
const int LED_PIN = 9;

void setup() {
  pinMode(BUTTON_PIN, INPUT_PULLUP);            // pressed reads LOW
  pinMode(LED_PIN, OUTPUT);
  Serial.begin(9600);
  randomSeed(micros());                         // a different wait each time
}

void loop() {
  long wait = random(2000, 5000);               // 2 to 5 seconds
  unsigned long start = millis();
  while (millis() - start < (unsigned long)wait) {
    if (digitalRead(BUTTON_PIN) == LOW) {       // pressed before the light
      Serial.println("Too early: wait for the light");
      while (digitalRead(BUTTON_PIN) == LOW) {}
      delay(1000);
      return;
    }
  }

  digitalWrite(LED_PIN, HIGH);                  // go
  unsigned long t0 = millis();
  while (digitalRead(BUTTON_PIN) == HIGH) {
    if (millis() - t0 > 2000) break;            // no press within 2 seconds
  }
  unsigned long t = millis() - t0;
  digitalWrite(LED_PIN, LOW);

  if (t > 2000) {
    Serial.println("Too slow");
  } else {
    Serial.print(t);
    Serial.println(" ms");
  }
  while (digitalRead(BUTTON_PIN) == LOW) {}     // wait for the button to come up
  delay(1500);
}
