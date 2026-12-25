// Temperature alarm: DHT22 on D2, LED (through 220 Ohm) on D9.
// Wiring: VDD -> 5V, DATA -> D2, GND -> GND_1
//         LED anode -> 220 Ohm -> D9, cathode -> GND_2
// Libraries: "DHT sensor library", "Adafruit Unified Sensor"

#include <DHT.h>

const int DHT_PIN = 2;
const int LED_PIN = 9;
const float ALARM_C = 28.0;     // the LED lights above this temperature

DHT dht(DHT_PIN, DHT22);

void setup() {
  pinMode(LED_PIN, OUTPUT);
  Serial.begin(9600);
  dht.begin();
  delay(1000);                  // the DHT22 needs about 1 s after power-up
}

void loop() {
  float t = dht.readTemperature();    // Celsius
  if (isnan(t)) {
    Serial.println("read failed: check wiring and the pull-up");
    digitalWrite(LED_PIN, LOW);
  } else {
    bool hot = t > ALARM_C;
    digitalWrite(LED_PIN, hot ? HIGH : LOW);
    Serial.print(t, 1);
    Serial.println(hot ? " C  ALARM" : " C");
  }
  delay(2000);                  // the sensor needs 2 s between readings
}
