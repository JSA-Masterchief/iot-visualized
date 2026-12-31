// Read audio samples from the ICS-43434 I2S microphone on an ESP32 with the core's ESP_I2S library and print the peak level.
// Wiring: 3V -> 3V3, GND -> GND, BCLK -> GPIO 26, LRCLK -> GPIO 25, DOUT -> GPIO 22. SEL stays unconnected (left channel).

#include <ESP_I2S.h>

I2SClass i2s;
const int PIN_BCLK = 26;
const int PIN_LRC = 25;
const int PIN_DOUT = 22;

void setup() {
  Serial.begin(115200);
  i2s.setPins(PIN_BCLK, PIN_LRC, -1, PIN_DOUT);
  if (!i2s.begin(I2S_MODE_STD, 16000, I2S_DATA_BIT_WIDTH_32BIT, I2S_SLOT_MODE_MONO)) {
    Serial.println("I2S did not start");
    while (true) delay(1000);
  }
}

void loop() {
  int32_t buf[256];
  size_t got = i2s.readBytes((char *)buf, sizeof(buf));
  long peak = 0;
  for (size_t i = 0; i < got / 4; i++) {
    long v = buf[i] >> 14;                // keep the top 18 bits
    if (v < 0) v = -v;
    if (v > peak) peak = v;
  }
  Serial.println(peak);
}
