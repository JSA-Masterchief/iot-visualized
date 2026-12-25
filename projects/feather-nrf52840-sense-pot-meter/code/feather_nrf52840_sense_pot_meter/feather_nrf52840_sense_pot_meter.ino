#include <Adafruit_TinyUSB.h>  // brings in the USB serial (Serial) that the core links against

// Pot meter on the Adafruit Feather nRF52840 Sense.
// Pot: GND on one end, 3V (3.3 V) on the other, wiper on A0.

const uint8_t POT_PIN = A0;
const int ADC_BITS = 10;
const int ADC_MAX = (1 << ADC_BITS) - 1;   // 1023
const float VREF = 3.3;                    // the 3.3 V supply is the reference
const int AVERAGE_READS = 16;

void setup() {
  Serial.begin(115200);
  analogReadResolution(ADC_BITS);
}

void loop() {
  long sum = 0;
  for (int i = 0; i < AVERAGE_READS; i++) {
    sum += analogRead(POT_PIN);
  }
  float raw = (float)sum / AVERAGE_READS;
  float volts = raw * VREF / ADC_MAX;

  Serial.print("raw ");
  Serial.print(raw, 0);
  Serial.print("  volts ");
  Serial.println(volts, 3);
  delay(500);
}
