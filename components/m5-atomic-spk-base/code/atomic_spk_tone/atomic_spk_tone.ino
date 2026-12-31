// Atomic SPK Base: writes a square-wave tone into the I2S output the NS4168 reads.
// Atomic base on an Atom host (Atom-Lite, Atom-Matrix, AtomS3 or AtomS3-Lite). The pins used here are set in the
// defines below: copy them from the Atomic-Bus PinMap and from the host pin table on this base's docs page.
// The sketch is a starting point: read the base's own Arduino example for its command set.
#include <ESP_I2S.h>   // I2S class of the ESP32 Arduino core 3.x

// Set these to the Atom host's pins for LRCLK, BLCK and DATA (docs host table).
#define I2S_LRCLK 21
#define I2S_BLCK  22
#define I2S_DATA  23

I2SClass i2s;

void setup() {
  i2s.setPins(I2S_BLCK, I2S_LRCLK, I2S_DATA);
  // 16 kHz is inside the docs' 8 kHz to 96 kHz range
  i2s.begin(I2S_MODE_STD, 16000, I2S_DATA_BIT_WIDTH_16BIT, I2S_SLOT_MODE_MONO);
}

void loop() {
  static int16_t buf[256];
  static int phase = 0;
  for (int i = 0; i < 256; i++) {
    buf[i] = ((phase / 40) & 1) ? 6000 : -6000;   // about 200 Hz square wave
    phase++;
  }
  i2s.write((uint8_t *)buf, sizeof(buf));
}
