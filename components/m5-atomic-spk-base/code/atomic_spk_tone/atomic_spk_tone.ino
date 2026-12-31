// Atomic SPK Base: writes a square-wave tone into the I2S output the NS4168 reads.
// Atomic base on an Atom host (Atom-Lite, Atom-Matrix, AtomS3 or AtomS3-Lite). The pins used here are set in the
// defines below: copy them from the Atomic-Bus PinMap and from the host pin table on this base's docs page.
// The sketch is a starting point: read the base's own Arduino example for its command set.
#include <driver/i2s.h>

// Set these to the Atom host's pins for LRCLK, BLCK and DATA (docs host table).
#define I2S_LRCLK 21
#define I2S_BLCK  22
#define I2S_DATA  23

void setup() {
  i2s_config_t cfg = {};
  cfg.mode = (i2s_mode_t)(I2S_MODE_MASTER | I2S_MODE_TX);
  cfg.sample_rate = 16000;     // inside the docs' 8 kHz to 96 kHz range
  cfg.bits_per_sample = I2S_BITS_PER_SAMPLE_16BIT;
  cfg.channel_format = I2S_CHANNEL_FMT_RIGHT_LEFT;
  cfg.communication_format = I2S_COMM_FORMAT_STAND_I2S;
  cfg.dma_buf_count = 4;
  cfg.dma_buf_len = 256;
  i2s_driver_install(I2S_NUM_0, &cfg, 0, NULL);
  i2s_pin_config_t pins = {};
  pins.bck_io_num = I2S_BLCK;
  pins.ws_io_num = I2S_LRCLK;
  pins.data_out_num = I2S_DATA;
  pins.data_in_num = I2S_PIN_NO_CHANGE;
  i2s_set_pin(I2S_NUM_0, &pins);
}

void loop() {
  static int16_t buf[256];
  static int phase = 0;
  for (int i = 0; i < 256; i++) {
    buf[i] = ((phase / 40) & 1) ? 6000 : -6000;   // about 200 Hz square wave
    phase++;
  }
  size_t written = 0;
  i2s_write(I2S_NUM_0, buf, sizeof(buf), &written, portMAX_DELAY);
}
