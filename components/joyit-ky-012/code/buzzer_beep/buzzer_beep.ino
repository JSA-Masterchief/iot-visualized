// Sound the KY-012 active buzzer on pin 13 for 4 s, then stay silent for 2 s (Joy-IT Arduino example).
int Buzzer = 13;

void setup() {
  pinMode(Buzzer, OUTPUT);
}

void loop() {
  digitalWrite(Buzzer, HIGH);
  delay(4000);
  digitalWrite(Buzzer, LOW);
  delay(2000);
}
