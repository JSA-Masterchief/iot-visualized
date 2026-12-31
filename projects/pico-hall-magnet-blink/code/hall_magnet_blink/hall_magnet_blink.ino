// Magnet switch on the Pico. Digital Hall sensor on GP14. LED on GP15 toggles on each
// new magnet detection. MAGNET_LEVEL is the level the sensor gives with a magnet near:
// test it once, and change it if your module reads the other way.
const int HALL_PIN = 14;
const int LED_PIN = 15;
const int MAGNET_LEVEL = LOW;

bool ledOn = false;
bool lastSeen = false;

void setup() {
  pinMode(HALL_PIN, INPUT);
  pinMode(LED_PIN, OUTPUT);
  digitalWrite(LED_PIN, LOW);
  Serial.begin(115200);
}

void loop() {
  bool seen = digitalRead(HALL_PIN) == MAGNET_LEVEL;
  if (seen && !lastSeen) {
    ledOn = !ledOn;
    digitalWrite(LED_PIN, ledOn ? HIGH : LOW);
    Serial.println(ledOn ? "magnet: LED on" : "magnet: LED off");
  }
  lastSeen = seen;
  delay(20);
}
