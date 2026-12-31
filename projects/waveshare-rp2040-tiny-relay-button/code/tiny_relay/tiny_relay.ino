// Button-switched relay on a Waveshare RP2040 Tiny. Relay input on GP14, button on
// GP15 (pull-up, pressed = LOW), state LED on GP13.
const int RELAY_PIN = 14;
const int BUTTON_PIN = 15;
const int LED_PIN = 13;

bool relayOn = false;
bool lastButton = HIGH;

void setRelay(bool on) {
  relayOn = on;
  digitalWrite(RELAY_PIN, on ? HIGH : LOW);
  digitalWrite(LED_PIN, on ? HIGH : LOW);
}

void setup() {
  pinMode(RELAY_PIN, OUTPUT);
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  pinMode(LED_PIN, OUTPUT);
  setRelay(false);
  Serial.begin(115200);
}

void loop() {
  bool b = digitalRead(BUTTON_PIN);
  if (lastButton == HIGH && b == LOW) {
    setRelay(!relayOn);
    Serial.println(relayOn ? "relay on" : "relay off");
    delay(30);
  }
  lastButton = b;
  delay(10);
}
