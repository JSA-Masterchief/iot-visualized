// Switch the KY-019 relay on pin 10 every second (Joy-IT Arduino example).
// HIGH closes COM to NO. Keep the load side wired only by someone qualified: mains is dangerous.
int relay = 10;
int delayTime = 1;

void setup() {
  pinMode(relay, OUTPUT);
}

void loop() {
  digitalWrite(relay, HIGH);
  delay(delayTime * 1000);
  digitalWrite(relay, LOW);
  delay(delayTime * 1000);
}
