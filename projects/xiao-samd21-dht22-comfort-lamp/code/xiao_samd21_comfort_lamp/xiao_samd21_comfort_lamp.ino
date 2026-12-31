// Comfort lamp on the Seeed XIAO SAMD21.
// A DHT22 on D0 reads humidity. Above 60 % the LED on D2 lights.
// The button on D3 forces the lamp on or off by hand.
#include <DHT.h>

const int DHT_PIN = 0;
const int LED_PIN = 2;
const int BUTTON_PIN = 3;
const float HUMID_LIMIT = 60.0;

DHT dht(DHT_PIN, DHT22);

bool forced = false;
bool forcedOn = false;
bool lastButton = HIGH;
unsigned long lastRead = 0;

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  dht.begin();
}

void loop() {
  bool button = digitalRead(BUTTON_PIN);
  if (button == LOW && lastButton == HIGH) {
    // cycle: automatic -> forced on -> forced off -> automatic
    if (!forced) {
      forced = true;
      forcedOn = true;
    } else if (forcedOn) {
      forcedOn = false;
    } else {
      forced = false;
    }
    Serial.print("mode: ");
    Serial.println(forced ? (forcedOn ? "forced on" : "forced off") : "automatic");
    delay(30);
  }
  lastButton = button;

  if (millis() - lastRead >= 2000) {
    lastRead = millis();
    float humidity = dht.readHumidity();
    if (isnan(humidity)) {
      Serial.println("sensor read failed");
      return;
    }
    Serial.print("humidity %: ");
    Serial.println(humidity, 1);

    bool on = forced ? forcedOn : (humidity > HUMID_LIMIT);
    digitalWrite(LED_PIN, on ? HIGH : LOW);
  }
}
