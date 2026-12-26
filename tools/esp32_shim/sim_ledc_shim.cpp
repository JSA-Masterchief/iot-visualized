// Added to the sketch ONLY in the build that runs in the browser simulator (tools/build_sim.py), never in what visitors flash.
// esp32sim (the WebAssembly ESP32) does not show LEDC / PWM outputs on the pad, so every LEDC change the sketch makes is
// reported on UART0 as  0x1E 'L' <gpio> ',' <duty> ',' <max duty> ',' <hz> 0x1F  and sim_esp32.js turns it back into a PWM waveform
// and strips it from the serial monitor. The sketch's own code is unchanged: the linker redirects the IDF LEDC driver calls here
// (-Wl,--wrap=...), which call the real driver first.
#include <Arduino.h>
#include "driver/ledc.h"
#include "esp_rom_sys.h"

extern "C" {
esp_err_t __real_ledc_timer_config(const ledc_timer_config_t *c);
esp_err_t __real_ledc_channel_config(const ledc_channel_config_t *c);
esp_err_t __real_ledc_set_pin(int gpio, ledc_mode_t m, ledc_channel_t ch);
esp_err_t __real_ledc_set_duty(ledc_mode_t m, ledc_channel_t ch, uint32_t duty);
esp_err_t __real_ledc_update_duty(ledc_mode_t m, ledc_channel_t ch);
esp_err_t __real_ledc_set_duty_and_update(ledc_mode_t m, ledc_channel_t ch, uint32_t duty, uint32_t hpoint);
esp_err_t __real_ledc_stop(ledc_mode_t m, ledc_channel_t ch, uint32_t idle);

static int s_pin[2][8];
static uint8_t s_timer[2][8];
static bool s_used[2][8];
static uint32_t s_freq[2][4], s_bits[2][4], s_duty[2][8];

static void rep(int m, int ch) {
  if (!s_used[m][ch] || s_pin[m][ch] < 0) return;
  int t = s_timer[m][ch];
  if (xPortInIsrContext()) return;              // never from an interrupt (fade callbacks)
  if (!Serial) Serial.begin(115200);            // the sketch's own console, so frames and its text never interleave across two UARTs
  char b[64];
  int n = snprintf(b, sizeof b, "\x1eL%d,%u,%u,%u\x1f", s_pin[m][ch], (unsigned)s_duty[m][ch], (unsigned)(1u << s_bits[m][t]), (unsigned)s_freq[m][t]);
  Serial.write((const uint8_t *)b, n);
}
esp_err_t __wrap_ledc_timer_config(const ledc_timer_config_t *c) {
  esp_err_t r = __real_ledc_timer_config(c);
  int m = c->speed_mode & 1, t = c->timer_num & 3;
  s_freq[m][t] = c->freq_hz; s_bits[m][t] = (uint32_t)c->duty_resolution;
  for (int ch = 0; ch < 8; ch++) if (s_used[m][ch] && s_timer[m][ch] == t) rep(m, ch);
  return r;
}
esp_err_t __wrap_ledc_channel_config(const ledc_channel_config_t *c) {
  esp_err_t r = __real_ledc_channel_config(c);
  int m = c->speed_mode & 1, ch = c->channel & 7;
  s_used[m][ch] = true; s_pin[m][ch] = c->gpio_num; s_timer[m][ch] = c->timer_sel & 3; s_duty[m][ch] = c->duty;
  rep(m, ch);
  return r;
}
esp_err_t __wrap_ledc_set_pin(int gpio, ledc_mode_t m, ledc_channel_t ch) {
  s_pin[m & 1][ch & 7] = gpio; s_used[m & 1][ch & 7] = true;
  return __real_ledc_set_pin(gpio, m, ch);
}
esp_err_t __wrap_ledc_set_duty(ledc_mode_t m, ledc_channel_t ch, uint32_t duty) {
  s_duty[m & 1][ch & 7] = duty;
  return __real_ledc_set_duty(m, ch, duty);
}
esp_err_t __wrap_ledc_update_duty(ledc_mode_t m, ledc_channel_t ch) {
  esp_err_t r = __real_ledc_update_duty(m, ch);
  rep(m & 1, ch & 7);
  return r;
}
esp_err_t __wrap_ledc_set_duty_and_update(ledc_mode_t m, ledc_channel_t ch, uint32_t duty, uint32_t hpoint) {
  s_duty[m & 1][ch & 7] = duty;
  esp_err_t r = __real_ledc_set_duty_and_update(m, ch, duty, hpoint);
  rep(m & 1, ch & 7);
  return r;
}
esp_err_t __wrap_ledc_stop(ledc_mode_t m, ledc_channel_t ch, uint32_t idle) {
  s_duty[m & 1][ch & 7] = idle ? (1u << s_bits[m & 1][s_timer[m & 1][ch & 7]]) : 0;
  esp_err_t r = __real_ledc_stop(m, ch, idle);
  rep(m & 1, ch & 7);
  return r;
}
}
