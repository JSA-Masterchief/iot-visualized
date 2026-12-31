// Read the HC-SR501 PIR on pin 2. HIGH means motion. The module needs about a minute to settle after power-up.
void setup() {
  pinMode(2, INPUT);
  Serial.begin(9600);
}

void loop() {
  Serial.println(digitalRead(2) ? "motion" : "no motion");
  delay(500);
}
