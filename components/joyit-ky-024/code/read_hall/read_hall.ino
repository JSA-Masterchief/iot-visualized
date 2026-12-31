// Read the KY-024 linear Hall sensor. The analog value is on A0 and the digital output on pin 7
// (Joy-IT manual uses the same two pins).
const int ANALOG_PIN = A0;
const int DIGITAL_PIN = 7;

void setup() {
  pinMode(DIGITAL_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(ANALOG_PIN);
  float volts = raw * 5.0 / 1023.0;
  Serial.print("Analog ");
  Serial.print(volts, 3);
  Serial.print(" V  digital ");
  Serial.println(digitalRead(DIGITAL_PIN));
  delay(300);
}
