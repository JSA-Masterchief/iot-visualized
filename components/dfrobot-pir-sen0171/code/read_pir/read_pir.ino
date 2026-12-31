// Print a message each time the SEN0171 PIR output goes high on D2.
// The wiki gives the output as high for about 2.3 to 3 seconds after motion.
const int PIR_PIN = 2;
int last = LOW;

void setup() {
  pinMode(PIR_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  int now = digitalRead(PIR_PIN);
  if (now == HIGH && last == LOW) {
    Serial.println("motion");
  }
  last = now;
  delay(100);
}
