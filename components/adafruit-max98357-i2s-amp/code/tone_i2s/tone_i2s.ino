// Play a 440 Hz tone through an I2S amplifier (MAX98357A) on an ESP32, using the core's legacy I2S driver.
// Wiring: Vin -> 5V (or 3.3 V), GND -> GND, DIN -> GPIO 22, BCLK -> GPIO 26, LRC -> GPIO 25.
// GAIN and SD are left unconnected: 9 dB gain, and the board's own resistor sets the stereo-average mode.
// The speaker goes to the + and - terminals, not to ground.

#include <string.h>
#include <math.h>
#include <driver/i2s.h>

const i2s_port_t PORT = I2S_NUM_0;
const int PIN_BCLK = 26;
const int PIN_LRC = 25;
const int PIN_DIN = 22;
const float SAMPLE_RATE = 22050.0;
const float FREQ = 440.0;

void setup() {
  i2s_config_t cfg;
  memset(&cfg, 0, sizeof(cfg));
  cfg.mode = (i2s_mode_t)(I2S_MODE_MASTER | I2S_MODE_TX);
  cfg.sample_rate = 22050;
  cfg.bits_per_sample = I2S_BITS_PER_SAMPLE_16BIT;
  cfg.channel_format = I2S_CHANNEL_FMT_RIGHT_LEFT;
  cfg.communication_format = I2S_COMM_FORMAT_STAND_I2S;
  cfg.intr_alloc_flags = ESP_INTR_FLAG_LEVEL1;
  cfg.dma_buf_count = 8;
  cfg.dma_buf_len = 64;
  cfg.use_apll = false;
  cfg.tx_desc_auto_clear = true;
  i2s_driver_install(PORT, &cfg, 0, NULL);

  i2s_pin_config_t pins;
  memset(&pins, 0, sizeof(pins));
  pins.bck_io_num = PIN_BCLK;
  pins.ws_io_num = PIN_LRC;
  pins.data_out_num = PIN_DIN;
  pins.data_in_num = I2S_PIN_NO_CHANGE;
  i2s_set_pin(PORT, &pins);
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
  size_t written = 0;
  i2s_write(PORT, frames, sizeof(frames), &written, portMAX_DELAY);
}
