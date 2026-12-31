// Show the level on the CT1780 one-wire data pin (D3). The wiki gives no one-wire timing or command set,
// so this sketch only reports high or low. It is a starting point for the protocol, not a temperature reading.
void setup() {
  pinMode(3, INPUT);
  Serial.begin(9600);
}

void loop() {
  Serial.println(digitalRead(3) == HIGH ? "high" : "low");
  delay(500);
}
