// Blink the red LED on pin 13 and print a counter over USB serial.
// No wiring needed. The guide says the red LED labelled #13 is pin 13.

void setup() {
  pinMode(13, OUTPUT);
  Serial.begin(115200);
  delay(1000);
}

void loop() {
  static unsigned long count = 0;
  digitalWrite(13, HIGH);
  Serial.print("tick ");
  Serial.println(count++);
  delay(500);
  digitalWrite(13, LOW);
  delay(500);
}
