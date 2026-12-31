// Read the SBC-PIR motion sensor on pin 2 (Joy-IT Arduino example: Sig to pin 2).
void setup() {
  pinMode(2, INPUT);
  pinMode(LED_BUILTIN, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  int motion = digitalRead(2);
  digitalWrite(LED_BUILTIN, motion);
  Serial.println(motion == HIGH ? "Movement detected" : "No movement detected");
  delay(1000);
}
