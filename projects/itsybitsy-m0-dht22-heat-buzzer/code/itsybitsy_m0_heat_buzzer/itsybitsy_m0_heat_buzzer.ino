// Heat warning on the Adafruit ItsyBitsy M0.
// A DHT22 on D2 reads the room. Above 28 C the LED on D9 lights and
// the passive buzzer on D10 beeps.
#include <DHT.h>

const int DHT_PIN = 2;
const int LED_PIN = 9;
const int BUZZER_PIN = 10;
const float LIMIT_C = 28.0;

DHT dht(DHT_PIN, DHT22);

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  dht.begin();
}

void loop() {
  float tempC = dht.readTemperature();
  if (isnan(tempC)) {
    Serial.println("sensor read failed, check the wires");
    delay(2000);
    return;
  }

  Serial.print("temperature C: ");
  Serial.println(tempC, 1);

  if (tempC > LIMIT_C) {
    digitalWrite(LED_PIN, HIGH);
    tone(BUZZER_PIN, 2200, 300);     // a short beep
  } else {
    digitalWrite(LED_PIN, LOW);
  }

  delay(2000);                       // the DHT22 needs about 2 s between reads
}
