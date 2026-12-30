// Dehumidifier with a switch-on band: the relay goes on above 60 % RH and off below 50 %.
// Wiring: Si7021 VIN -> 5V, GND -> GND_1, SCL -> SCL, SDA -> SDA
//         relay VCC -> 5V, GND -> GND_2, D -> D7 (load on COM and NO)
//         status LED anode -> D8 through 220 Ohm, cathode -> GND_2
// Libraries: "Adafruit Si7021 Library"

#include <Wire.h>
#include <Adafruit_Si7021.h>

Adafruit_Si7021 sensor = Adafruit_Si7021();
const int RELAY_PIN = 7;               // assumes HIGH turns the relay on
const int LED_PIN = 8;
const float ON_ABOVE = 60.0;           // percent relative humidity
const float OFF_BELOW = 50.0;          // the gap between the two is the hysteresis band
bool relayOn = false;

void setup() {
  Serial.begin(9600);
  pinMode(RELAY_PIN, OUTPUT);
  pinMode(LED_PIN, OUTPUT);
  if (!sensor.begin()) {
    Serial.println("Si7021 not found: check wiring");
    while (true) {}
  }
  digitalWrite(RELAY_PIN, LOW);
}

void loop() {
  float rh = sensor.readHumidity();
  if (rh > ON_ABOVE) {
    relayOn = true;
  } else if (rh < OFF_BELOW) {
    relayOn = false;
  }
  digitalWrite(RELAY_PIN, relayOn ? HIGH : LOW);
  digitalWrite(LED_PIN, relayOn ? HIGH : LOW);

  Serial.print(rh, 1);
  Serial.println(relayOn ? " %RH, dehumidifier ON" : " %RH, dehumidifier off");
  delay(2000);
}
