// Read the KY-039 heartbeat sensor on A0 and print the raw reading (Joy-IT wiring: 5 V white, GND grey, A0 black).
// A finger between the infrared LED and the phototransistor makes the reading pulse with the blood flow.
void setup() {
  Serial.begin(9600);
}

void loop() {
  Serial.println(analogRead(A0));
  delay(20);
}
