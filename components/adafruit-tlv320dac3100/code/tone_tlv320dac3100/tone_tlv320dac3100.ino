// Play a 440 Hz tone through the TLV320DAC3100 board on an ESP32, using the core's ESP_I2S library.
// Wiring: VIN -> 3V3 (or 5V), GND -> GND, BCK -> GPIO 26, WSEL -> GPIO 25, DIN -> GPIO 22. The I2S data lines are 3.3V only.
// The DAC must first be configured over I2C with the Adafruit TLV320 library (not shown): without that, nothing plays.

#include <ESP_I2S.h>
#include <math.h>

I2SClass i2s;
const int PIN_BCLK = 26;
const int PIN_WSEL = 25;
const int PIN_DIN = 22;
const int SAMPLE_RATE = 44100;
const float FREQ = 440.0;

void setup() {
  Serial.begin(115200);
  i2s.setPins(PIN_BCLK, PIN_WSEL, PIN_DIN);
  if (!i2s.begin(I2S_MODE_STD, SAMPLE_RATE, I2S_DATA_BIT_WIDTH_16BIT, I2S_SLOT_MODE_STEREO)) {
    Serial.println("I2S did not start");
    while (true) delay(1000);
  }
}

void loop() {
  static float phase = 0;
  int16_t frames[256];   // 128 stereo frames: left, right, left, right ...
  for (int i = 0; i < 256; i += 2) {
    int16_t s = (int16_t)(8000.0 * sin(phase));
    frames[i] = s;
    frames[i + 1] = s;
    phase += 2.0 * PI * FREQ / SAMPLE_RATE;
    if (phase > 2.0 * PI) phase -= 2.0 * PI;
  }
  i2s.write((uint8_t *)frames, sizeof(frames));
}
