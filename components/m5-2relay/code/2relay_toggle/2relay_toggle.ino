// Switch both relays
// Switches both relays on and off once a second and prints the state.
// Wiring: RELAY-1 (white) -> D2, RELAY-2 (yellow) -> D3, plus 5V and GND.
// The docs say the relays are driven directly by a logic level. They do not say which level closes a contact,
// so test with nothing connected to the contacts first.
// Mains (AC 250 V) on the contacts needs an enclosure and proper wiring.
const int RELAY_1 = 2;
const int RELAY_2 = 3;

void setup() {
  pinMode(RELAY_1, OUTPUT);
  pinMode(RELAY_2, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(RELAY_1, HIGH);
  digitalWrite(RELAY_2, LOW);
  Serial.println("relay 1 HIGH, relay 2 LOW");
  delay(1000);
  digitalWrite(RELAY_1, LOW);
  digitalWrite(RELAY_2, HIGH);
  Serial.println("relay 1 LOW, relay 2 HIGH");
  delay(1000);
}
