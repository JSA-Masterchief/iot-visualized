// TMP36 thermometer on the Arduino Nano Every.
// TMP36 wiring: +Vs to 5V, Vout to A0, GND to GND_1.
// From the TMP36 data: 750 mV at 25 C, and 10 mV per degree Celsius.

const uint8_t TMP_PIN = A0;
const float SUPPLY_VOLTS = 5.0;      // assumed reference: the 5 V supply
const int ADC_MAX = 1023;            // analogRead() returns 0 to 1023
const float VOLTS_AT_25C = 0.750;
const float VOLTS_PER_C = 0.010;

void setup() {
  Serial.begin(115200);
}

void loop() {
  int raw = analogRead(TMP_PIN);
  float volts = raw * SUPPLY_VOLTS / ADC_MAX;
  float celsius = 25.0 + (volts - VOLTS_AT_25C) / VOLTS_PER_C;
  float fahrenheit = celsius * 9.0 / 5.0 + 32.0;

  Serial.print(volts, 3);
  Serial.print(" V  ");
  Serial.print(celsius, 1);
  Serial.print(" C  ");
  Serial.print(fahrenheit, 1);
  Serial.println(" F");
  delay(1000);
}
