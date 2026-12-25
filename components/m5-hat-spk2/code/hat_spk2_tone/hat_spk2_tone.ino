// Hat SPK2 (MAX98357A I2S amplifier): plays a 1 kHz tone through the Hat's speaker.
// Board: any ESP32 with the esp32:esp32:esp32 core; uses the core's ESP_I2S library.
// Wiring: HAT 3V3 and GND, I2S_BCLK = GPIO 26, I2S_LRCK = GPIO 25, I2S_DOUT = GPIO 27.
#include <ESP_I2S.h>
#include <math.h>

I2SClass i2s;
const int SAMPLE_RATE = 16000;
const int TONE_HZ = 1000;
int16_t buf[512];
double phase = 0.0;

void setup() {
  Serial.begin(115200);
  i2s.setPins(26, 25, 27);
  if (!i2s.begin(I2S_MODE_STD, SAMPLE_RATE, I2S_DATA_BIT_WIDTH_16BIT, I2S_SLOT_MODE_STEREO)) {
    Serial.println("I2S did not start");
    while (true) delay(1000);
  }
  Serial.println("Playing a 1 kHz tone");
}

void loop() {
  for (int i = 0; i < 256; i++) {
    int16_t s = (int16_t)(8000.0 * sin(phase));
    buf[2 * i] = s;
    buf[2 * i + 1] = s;
    phase += 2.0 * PI * TONE_HZ / SAMPLE_RATE;
    if (phase > 2.0 * PI) phase -= 2.0 * PI;
  }
  i2s.write((uint8_t *)buf, sizeof(buf));
}
