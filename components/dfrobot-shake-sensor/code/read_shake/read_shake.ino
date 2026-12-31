// Read the SEN0289 digital shake sensor on D2. The wiki says HIGH when still and a LOW pulse when shaken.
const int SHAKE_PIN = 2;

void setup() {
  pinMode(SHAKE_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  if (digitalRead(SHAKE_PIN) == LOW) {
    Serial.println("shake");
    delay(50);
  }
}
