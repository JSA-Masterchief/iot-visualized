// Soil moisture switches a relay: when the soil reads dry, the relay runs a pump for 5 s.
// Wiring: soil SIG -> A0, VCC -> 5V, GND -> GND_1
//         relay VCC -> 5V, GND -> GND_2, D -> D7
// Libraries: none. The pump is not one of the parts on this site: wire it through the relay contacts.

const int SOIL_PIN = A0;
const int RELAY_PIN = 7;
const int RELAY_ON = HIGH;                    // test first: if the relay clicks when D7 is LOW, use LOW
const int RELAY_OFF = (RELAY_ON == HIGH) ? LOW : HIGH;
const int DRY_LEVEL = 400;                    // a starting guess: the reading below this means dry
const unsigned long PUMP_MS = 5000;

void setup() {
  pinMode(RELAY_PIN, OUTPUT);
  digitalWrite(RELAY_PIN, RELAY_OFF);         // start switched off
  Serial.begin(9600);
}

void loop() {
  int raw = analogRead(SOIL_PIN);
  Serial.print("soil raw: ");
  Serial.println(raw);
  if (raw < DRY_LEVEL) {
    digitalWrite(RELAY_PIN, RELAY_ON);
    delay(PUMP_MS);
    digitalWrite(RELAY_PIN, RELAY_OFF);
  }
  delay(2000);
}
