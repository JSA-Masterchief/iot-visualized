#include <Adafruit_TinyUSB.h>  // brings in the USB serial (Serial) that the core links against

// TMP36 thermometer on the Adafruit ItsyBitsy nRF52840 Express.
// TMP36 wiring: +Vs to 3V, Vout to A1, GND to GND.
// From the TMP36 data: 750 mV at 25 C, and 10 mV per degree Celsius.

const uint8_t TMP_PIN = A1;
const int ADC_BITS = 10;
const int ADC_MAX = (1 << ADC_BITS) - 1;
const float VREF = 3.3;              // the 3.3 V supply is the reference
const float VOLTS_AT_25C = 0.750;
const float VOLTS_PER_C = 0.010;
const int AVERAGE_READS = 16;

void setup() {
  Serial.begin(115200);
  analogReadResolution(ADC_BITS);
}

float readVolts() {
  long sum = 0;
  for (int i = 0; i < AVERAGE_READS; i++) {
    sum += analogRead(TMP_PIN);
  }
  float raw = (float)sum / AVERAGE_READS;
  return raw * VREF / ADC_MAX;
}

void loop() {
  float volts = readVolts();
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
