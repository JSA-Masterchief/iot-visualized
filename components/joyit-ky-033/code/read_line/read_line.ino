// Read the KY-033 line-tracking sensor on pin 10 (Joy-IT manual uses pin 10).
// The manual says the sensor reports whether it is over a line; check the polarity on your track.
const int SENSOR_PIN = 10;

void setup() {
  pinMode(SENSOR_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  Serial.println(digitalRead(SENSOR_PIN) == HIGH ? "over a line" : "off the line");
  delay(200);
}
