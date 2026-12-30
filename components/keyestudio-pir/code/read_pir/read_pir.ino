// Read the PIR motion sensor on D3. The wiki says the S pin is high while motion is detected.
const int PIR_PIN = 3;

void setup() {
  pinMode(PIR_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  if (digitalRead(PIR_PIN) == HIGH) {
    Serial.println("motion");
  } else {
    Serial.println("still");
  }
  delay(500);
}
