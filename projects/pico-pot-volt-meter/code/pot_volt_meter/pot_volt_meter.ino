// Pot volt meter on the Raspberry Pi Pico.
// Pot ends: GND (pin 3) and 3V3 (pin 36). Wiper: GP26 (ADC0, pin 31).

const uint8_t POT_PIN = 26;        // GP26 = ADC0
const int ADC_BITS = 12;           // the RP2040 ADC is 12-bit
const int ADC_MAX = (1 << ADC_BITS) - 1;
const float VREF = 3.3;            // the 3V3 rail the pot is wired to
const int AVERAGE_READS = 16;      // the wiper jitters by a count or two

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
