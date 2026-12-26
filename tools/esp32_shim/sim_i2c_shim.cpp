// Added to the sketch ONLY in the build that runs in the browser simulator (tools/build_sim.py), never in what visitors flash.
// esp32sim (the WebAssembly ESP32) has no hook to attach I2C devices from JavaScript, so Wire's three transfer calls are replaced
// (-Wl,--wrap=i2cWrite ...) by a small client of the page: each transaction goes out on UART0 as a frame and the page's device
// models (BME280, MPU6050, SSD1306, VL53L0X ...) answer on the same wire.
//   out:  0x1E 'I' <W|R|X> ',' <bus> ',' <addr7> ',' <read count> ',' <hex bytes to write> 0x1F
//   in :  0x1E 'A' <1 = ack | 0 = nack> ',' <hex bytes read> 0x1F
// A write to an address that already answered is not waited for (it is queued in order), so a 1 KB OLED refresh does not cost one
// round trip per 16 bytes; probes, first contact and every read wait for the reply. The sketch's own Wire / library code is unchanged.
#include <Arduino.h>

extern "C" {
static bool s_known[128];

static void put_frame(char kind, uint8_t bus, uint16_t addr, const uint8_t *w, size_t wn, size_t rn) {
  static const char H[] = "0123456789abcdef";
  size_t cap = 40 + wn * 2;
  char *b = (char *)malloc(cap);
  if (!b) return;
  size_t n = 0;
  b[n++] = 0x1e; b[n++] = 'I'; b[n++] = kind; b[n++] = ',';
  n += snprintf(b + n, 32, "%u,%u,%u,", (unsigned)bus, (unsigned)addr, (unsigned)rn);
  for (size_t i = 0; i < wn; i++) { b[n++] = H[w[i] >> 4]; b[n++] = H[w[i] & 15]; }
  b[n++] = 0x1f;
  Serial.write((const uint8_t *)b, n);
  free(b);
}

static int hexv(int c) { return c >= '0' && c <= '9' ? c - '0' : c >= 'a' && c <= 'f' ? c - 'a' + 10 : -1; }

// wait for the page's answer; returns 1 ack, 0 nack, -1 timeout. Read bytes go to out (up to cap).
static int get_reply(uint8_t *out, size_t cap, size_t *got) {
  uint32_t t0 = millis();
  int state = 0, ack = -1, hi = -1;
  size_t n = 0;
  while (millis() - t0 < 3000) {
    if (!Serial.available()) { vTaskDelay(1); continue; }
    int c = Serial.read();
    if (state == 0) { if (c == 0x1e) state = 1; continue; }
    if (state == 1) { if (c == 'A') state = 2; else state = 0; continue; }
    if (state == 2) { ack = c == '1'; state = 3; continue; }
    if (state == 3) { if (c == ',') state = 4; continue; }
    if (c == 0x1f) { if (got) *got = n; return ack; }
    int v = hexv(c);
    if (v < 0) continue;
    if (hi < 0) hi = v; else { if (n < cap && out) out[n] = (uint8_t)(hi * 16 + v); n++; hi = -1; }
  }
  if (got) *got = 0;
  return -1;
}

static int code(int ack) { return ack == 1 ? ESP_OK : ack == 0 ? ESP_FAIL : ESP_ERR_TIMEOUT; }

esp_err_t __wrap_i2cWrite(uint8_t num, uint16_t address, const uint8_t *buff, size_t size, uint32_t timeOutMillis) {
  if (!Serial) Serial.begin(115200);
  address &= 127;
  bool quick = size > 0 && s_known[address];
  put_frame('W', num, address, buff, size, 0);
  if (quick) return ESP_OK;
  int ack = get_reply(NULL, 0, NULL);
  if (ack == 1) s_known[address] = true;
  return (esp_err_t)code(ack);
}

esp_err_t __wrap_i2cRead(uint8_t num, uint16_t address, uint8_t *buff, size_t size, uint32_t timeOutMillis, size_t *readCount) {
  if (!Serial) Serial.begin(115200);
  address &= 127;
  put_frame('R', num, address, NULL, 0, size);
  size_t got = 0;
  int ack = get_reply(buff, size, &got);
  if (readCount) *readCount = ack == 1 ? (got < size ? got : size) : 0;
  if (ack == 1) s_known[address] = true;
  return (esp_err_t)code(ack);
}

esp_err_t __wrap_i2cWriteReadNonStop(uint8_t num, uint16_t address, const uint8_t *wbuff, size_t wsize, uint8_t *rbuff, size_t rsize, uint32_t timeOutMillis, size_t *readCount) {
  if (!Serial) Serial.begin(115200);
  address &= 127;
  put_frame('X', num, address, wbuff, wsize, rsize);
  size_t got = 0;
  int ack = get_reply(rbuff, rsize, &got);
  if (readCount) *readCount = ack == 1 ? (got < rsize ? got : rsize) : 0;
  if (ack == 1) s_known[address] = true;
  return (esp_err_t)code(ack);
}
}
