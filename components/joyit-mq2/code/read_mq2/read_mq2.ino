// Read the SEN-MQ2 gas sensor: analog output on A0, digital threshold output on pin 2.
// The sensor needs a warm-up time before the numbers mean anything (Joy-IT manual) and it gets hot in use.
const int DOUT_PIN = 2;

void setup() {
  Serial.begin(9600);
  pinMode(DOUT_PIN, INPUT);
}

void loop() {
  int raw = analogRead(A0);
  float volts = raw * 5.0 / 1023.0;
  Serial.print("A0 = ");
  Serial.print(raw);
  Serial.print(" (");
  Serial.print(volts, 2);
  Serial.print(" V), D0 = ");
  Serial.println(digitalRead(DOUT_PIN));
  delay(500);
}
