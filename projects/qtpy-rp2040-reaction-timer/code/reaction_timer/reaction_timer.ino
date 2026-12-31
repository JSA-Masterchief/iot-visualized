// Reaction timer on an Adafruit QT Py RP2040. Button on A0 (pull-up, pressed = LOW),
// signal LED on A1, buzzer on A2. Each round waits a random time, then lights the LED.
const int BUTTON_PIN = A0;
const int LED_PIN = A1;
const int BUZZER_PIN = A2;
const unsigned long MIN_WAIT = 2000, MAX_WAIT = 5000;

void setup() {
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  pinMode(LED_PIN, OUTPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  randomSeed(analogRead(A3));     // a floating input gives a different seed each time
  Serial.begin(115200);
  Serial.println("Press the button to start a round.");
}

void waitForRelease() {
  while (digitalRead(BUTTON_PIN) == LOW) delay(5);
}

void loop() {
  while (digitalRead(BUTTON_PIN) == HIGH) delay(5);   // wait for a press to start
  waitForRelease();
  delay(200);

  unsigned long wait = random(MIN_WAIT, MAX_WAIT);
  unsigned long start = millis();
  bool early = false;
  while (millis() - start < wait) {
    if (digitalRead(BUTTON_PIN) == LOW) {
      early = true;
      break;
    }
    delay(1);
  }
  if (early) {
    Serial.println("TOO SOON. Wait for the light next time.");
    delay(1000);
    waitForRelease();
    return;
  }

  digitalWrite(LED_PIN, HIGH);
  tone(BUZZER_PIN, 1000, 80);
  unsigned long lit = millis();
  while (digitalRead(BUTTON_PIN) == HIGH) delay(1);
  unsigned long reaction = millis() - lit;
  digitalWrite(LED_PIN, LOW);

  Serial.print("Reaction: ");
  Serial.print(reaction);
  Serial.println(" ms");
  waitForRelease();
  delay(1500);
}
