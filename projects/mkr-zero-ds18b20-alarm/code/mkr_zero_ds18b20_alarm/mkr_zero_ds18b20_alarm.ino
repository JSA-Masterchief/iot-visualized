// Fridge temperature alarm on the Arduino MKR Zero.
// A DS18B20 on D2 reads the temperature. Above 8 C the LED on D3 lights and
// the passive buzzer on D4 chirps. It clears below 7 C.
#include <OneWire.h>
#include <DallasTemperature.h>

const int PROBE_PIN = 2;
const int LED_PIN = 3;
const int BUZZER_PIN = 4;
const float ALARM_C = 8.0;
const float CLEAR_C = 7.0;

OneWire bus(PROBE_PIN);
DallasTemperature sensors(&bus);
bool alarmOn = false;

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  sensors.begin();
}

void loop() {
  sensors.requestTemperatures();
  float tempC = sensors.getTempCByIndex(0);

  if (tempC == DEVICE_DISCONNECTED_C) {
    Serial.println("probe not found, check the wires");
    delay(2000);
    return;
  }

  Serial.print("temperature C ");
  Serial.println(tempC, 2);

  if (!alarmOn && tempC > ALARM_C) alarmOn = true;
  if (alarmOn && tempC < CLEAR_C) alarmOn = false;

  digitalWrite(LED_PIN, alarmOn ? HIGH : LOW);
  if (alarmOn) {
    tone(BUZZER_PIN, 2000, 150);
  }

  delay(2000);
}
