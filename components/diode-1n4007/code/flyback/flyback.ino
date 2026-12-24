// Switch a 5 V relay from pin 7 through an NPN transistor, with a flyback diode.
// Wiring:
//   D7 -> 1 kOhm -> PN2222A base;  emitter -> GND;  collector -> relay coil pin 2
//   relay coil pin 1 -> 5V
//   1N4007 across the coil: band (cathode) to 5V, anode to the collector side
// The diode catches the coil's voltage spike when the transistor switches off.

const int RELAY = 7;

void setup() {
  pinMode(RELAY, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(RELAY, HIGH);
  Serial.println("relay ON  (COM connected to NO)");
  delay(2000);
  digitalWrite(RELAY, LOW);
  Serial.println("relay OFF (COM connected to NC)");
  delay(2000);
}
