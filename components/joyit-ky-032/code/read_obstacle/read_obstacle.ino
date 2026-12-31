// Read the KY-032 IR obstacle sensor on D2. The datasheet does not give the output polarity,
// so this sketch prints the raw level and you decide which level means "obstacle" by testing.
const int OUT_PIN = 2;

void setup() {
  pinMode(OUT_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  Serial.println(digitalRead(OUT_PIN) == HIGH ? "HIGH" : "LOW");
  delay(200);
}
