// Relay timer: the relay on D7 is on for 5 seconds, then off for 10 seconds, forever.
// Wiring: relay VCC -> 5V, GND -> GND_1, D -> D7. The load goes on COM and NO (not NC).
// The wiki does not give the control's active level: this sketch assumes HIGH turns the relay on.

const int RELAY_PIN = 7;
const unsigned long ON_MS = 5000;
const unsigned long OFF_MS = 10000;

bool on = false;
unsigned long changedAt = 0;

void setRelay(bool state) {
  on = state;
  digitalWrite(RELAY_PIN, on ? HIGH : LOW);
  changedAt = millis();
  Serial.println(on ? "relay ON" : "relay OFF");
}

void setup() {
  pinMode(RELAY_PIN, OUTPUT);
  Serial.begin(9600);
  setRelay(false);
}

void loop() {
  unsigned long elapsed = millis() - changedAt;
  if (on && elapsed >= ON_MS) setRelay(false);
  if (!on && elapsed >= OFF_MS) setRelay(true);
}
