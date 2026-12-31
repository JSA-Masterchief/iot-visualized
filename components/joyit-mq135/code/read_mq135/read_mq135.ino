// Read the SEN-MQ135 gas sensor module: analog output on A0, digital threshold output on pin 2.
// The sensor needs a warm-up phase before the readings mean anything (Joy-IT datasheet) and it gets hot in use.
const int DOUT_PIN = 2;

void setup() {
  Serial.begin(9600);
  pinMode(DOUT_PIN, INPUT);
}

void loop() {
  int raw = analogRead(A0);
  Serial.print("A0 = ");
  Serial.print(raw);
  Serial.print(" (");
  Serial.print(raw * 5.0 / 1023.0, 2);
  Serial.print(" V), D0 = ");
  Serial.println(digitalRead(DOUT_PIN));
  delay(500);
}
