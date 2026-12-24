// Read a potentiometer on GPIO34 and print the voltage.
// Wiring: pot ends to 3V3 and GND, wiper to GPIO34.
// GPIO34 is on ADC1, so this keeps working after you turn Wi-Fi on
// (ADC2 pins stop reading while Wi-Fi is active).

const int POT_PIN = 34;   // input only, ADC1_CH6

void setup() {
  Serial.begin(115200);
  analogReadResolution(12);          // 0..4095
}

void loop() {
  int raw = analogRead(POT_PIN);
  int mv = analogReadMilliVolts(POT_PIN);   // calibrated by the chip's eFuse values
  Serial.printf("raw %4d  ->  %4d mV\n", raw, mv);
  delay(250);
}
