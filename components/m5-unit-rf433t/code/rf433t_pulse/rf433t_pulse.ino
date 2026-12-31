// Unit RF433T: pulses the RF_TX line so you can check the wiring with a meter or a receiver.
// This is not a data link: the docs' RF433 T/R example sets the real format.
// Wiring: Grove black to GND, red to 5V, yellow (RF_TX) to D2. The white wire is not connected.
#define RF_TX_PIN 2

void setup() {
  pinMode(RF_TX_PIN, OUTPUT);
  digitalWrite(RF_TX_PIN, LOW);
}

void loop() {
  for (int i = 0; i < 4; i++) {
    digitalWrite(RF_TX_PIN, HIGH);
    delay(50);
    digitalWrite(RF_TX_PIN, LOW);
    delay(50);
  }
  delay(2000);
}
