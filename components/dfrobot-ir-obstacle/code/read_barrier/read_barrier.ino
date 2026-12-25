// Read the IR obstacle sensor on D2. The sensor's output is LOW when something is in front of it.
const int SENSOR_PIN = 2;

void setup() {
  pinMode(SENSOR_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  bool blocked = digitalRead(SENSOR_PIN) == LOW;
  Serial.println(blocked ? "barrier" : "clear");
  delay(200);
}
