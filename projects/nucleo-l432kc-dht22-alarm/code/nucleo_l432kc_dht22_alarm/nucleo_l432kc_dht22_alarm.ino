// Humidity alarm on the Nucleo-32 L432KC.
// A DHT22 on D2 reads humidity. Above 65 % the LED on D3 lights and the
// passive buzzer on D9 beeps. It turns off again below 60 %.
#include <DHT.h>

const int DHT_PIN = 2;
const int LED_PIN = 3;
const int BUZZER_PIN = 9;
const float ON_LEVEL = 65.0;
const float OFF_LEVEL = 60.0;

DHT dht(DHT_PIN, DHT22);
bool alarmOn = false;

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  dht.begin();
}

void loop() {
  float humid = dht.readHumidity();
  float tempC = dht.readTemperature();

  if (isnan(humid) || isnan(tempC)) {
    Serial.println("sensor read failed");
    delay(2000);
    return;
  }

  Serial.print("humidity % ");
  Serial.print(humid, 1);
  Serial.print("  temp C ");
  Serial.println(tempC, 1);

  if (!alarmOn && humid > ON_LEVEL) alarmOn = true;
  if (alarmOn && humid < OFF_LEVEL) alarmOn = false;

  digitalWrite(LED_PIN, alarmOn ? HIGH : LOW);
  if (alarmOn) {
    tone(BUZZER_PIN, 1800, 400);
  }

  delay(2000);                     // the DHT22 needs about 2 s between reads
}
