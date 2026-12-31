// Switch the DFR0251 relay on and off every two seconds through D7.
// The load is not wired in this example: only the control input is driven.
const int RELAY_PIN = 7;

void setup() {
  pinMode(RELAY_PIN, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(RELAY_PIN, HIGH);
  Serial.println("COM to NO (relay on)");
  delay(2000);
  digitalWrite(RELAY_PIN, LOW);
  Serial.println("COM to NC (relay off)");
  delay(2000);
}
