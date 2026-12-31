// Read the SEN0185 digital Hall sensor on D2 and print its level.
// The wiki gives no output level or switching rule, so the sketch prints HIGH or LOW only.
const int HALL_PIN = 2;

void setup() {
  pinMode(HALL_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  Serial.println(digitalRead(HALL_PIN) == HIGH ? "HIGH" : "LOW");
  delay(200);
}
