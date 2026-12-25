// Hat SPK2 (MAX98357A I2S amplifier): plays a 1 kHz tone through the Hat's speaker.
// Board: any ESP32 with the esp32:esp32:esp32 core, which includes the driver/i2s.h legacy I2S API.
// Wiring: HAT 3V3 and GND, I2S_BCLK = GPIO 26, I2S_LRCK = GPIO 25, I2S_DOUT = GPIO 27.
#include <driver/i2s.h>
#include <math.h>

const i2s_port_t PORT = I2S_NUM_0;
const int SAMPLE_RATE = 16000;
const int TONE_HZ = 1000;
int16_t buf[512];
double phase = 0.0;

void setup() {
  Serial.begin(115200);
  i2s_config_t cfg = {
    .mode = (i2s_mode_t)(I2S_MODE_MASTER | I2S_MODE_TX),
    .sample_rate = SAMPLE_RATE,
    .bits_per_sample = I2S_BITS_PER_SAMPLE_16BIT,
    .channel_format = I2S_CHANNEL_FMT_RIGHT_LEFT,
    .communication_format = I2S_COMM_FORMAT_STAND_I2S,
    .intr_alloc_flags = ESP_INTR_FLAG_LEVEL1,
    .dma_buf_count = 8,
    .dma_buf_len = 256,
    .use_apll = false,
    .tx_desc_auto_clear = true,
    .fixed_mclk = 0
  };
  i2s_pin_config_t pins = {
    .bck_io_num = 26,
    .ws_io_num = 25,
    .data_out_num = 27,
    .data_in_num = I2S_PIN_NO_CHANGE
  };
  i2s_driver_install(PORT, &cfg, 0, NULL);
  i2s_set_pin(PORT, &pins);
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
  size_t written = 0;
  i2s_write(PORT, buf, sizeof(buf), &written, portMAX_DELAY);
}
