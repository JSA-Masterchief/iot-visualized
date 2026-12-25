// Watch the SEN0018 output on D2. The wiki says the output goes LOW when it sees movement.
const int PIR_PIN = 2;
int last = HIGH;

void setup() {
  pinMode(PIR_PIN, INPUT);
  Serial.begin(9600);
  Serial.println("Waiting 2 seconds for the sensor to settle...");
  delay(2000);
}

void loop() {
  int now = digitalRead(PIR_PIN);
  if (now != last) {
    if (now == LOW) {
      Serial.println("motion");
    } else {
      Serial.println("still");
    }
    last = now;
  }
  delay(50);
}
