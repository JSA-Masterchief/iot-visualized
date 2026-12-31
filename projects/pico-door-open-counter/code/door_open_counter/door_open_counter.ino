// Door open counter on the Pico. Reed switch on GP14 (INPUT_PULLUP): LOW when the
// magnet is close (door shut), HIGH when the door is open. LED on GP15 follows the door.
const int DOOR_PIN = 14;
const int LED_PIN = 15;
unsigned long openings = 0;
bool wasOpen = false;

void setup() {
  pinMode(DOOR_PIN, INPUT_PULLUP);
  pinMode(LED_PIN, OUTPUT);
  Serial.begin(115200);
  Serial.println("Door counter ready");
}

void loop() {
  bool isOpen = digitalRead(DOOR_PIN) == HIGH;   // the magnet is away from the reed
  if (isOpen && !wasOpen) {
    openings++;
    Serial.print("Door opened. Count: ");
    Serial.println(openings);
  }
  if (!isOpen && wasOpen) {
    Serial.println("Door closed.");
  }
  wasOpen = isOpen;
  digitalWrite(LED_PIN, isOpen ? HIGH : LOW);
  delay(20);
}
