// Read the Gravity digital output on D2. The wiki says the output is digital; it does not say which level
// is pressed or switched on, so check it on your board before you trust the reading.
const int DO_PIN = 2;

void setup() {
  pinMode(DO_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  Serial.println(digitalRead(DO_PIN) == HIGH ? "high" : "low");
  delay(200);
}
