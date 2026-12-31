// Read the SEN0019 infrared proximity sensor on D2 and print its state.
// The wiki gives no output level, so the sketch prints HIGH or LOW only.
const int PROX_PIN = 2;

void setup() {
  pinMode(PROX_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  Serial.println(digitalRead(PROX_PIN) == HIGH ? "HIGH" : "LOW");
  delay(200);
}
