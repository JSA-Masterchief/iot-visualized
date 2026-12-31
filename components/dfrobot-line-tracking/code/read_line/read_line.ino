// Read the SEN0017 digital line tracking sensor on D2 and print the level.
// The wiki says the output is TTL: HIGH over a white surface, LOW over a black one.
const int SENSOR_PIN = 2;

void setup() {
  pinMode(SENSOR_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  int level = digitalRead(SENSOR_PIN);
  Serial.println(level == HIGH ? "HIGH (white)" : "LOW (black)");
  delay(200);
}
