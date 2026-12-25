// Blink the on-board LED on GPIO5 and print the raw ADC value of VP (GPIO36, ADC1 channel 0) once a second.
// VP is input only and takes at most 3.3 V. No library is needed.

const int LED_PIN = 5;

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  analogReadResolution(12);
}

void loop() {
  digitalWrite(LED_PIN, HIGH);
  delay(500);
  digitalWrite(LED_PIN, LOW);
  Serial.print("VP raw: ");
  Serial.println(analogRead(36));
  delay(500);
}
