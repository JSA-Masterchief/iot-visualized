// Read PM1.0, PM2.5 and PM10 from the SEN0177 (HK-A5 datasheet protocol) over SoftwareSerial.
// The sensor sends a 32-byte frame: 0x42 0x4D, a length, 13 data words and a 16-bit check code.
// Values are in ug/m3. SET is tied high in the wiring, so the sensor samples continuously.
#include <SoftwareSerial.h>

SoftwareSerial pmSerial(2, 3);  // D2 receives the sensor's TXD; D3 would send to its RXD (not used)
const int FRAME_LEN = 32;
byte frame[FRAME_LEN];

// Fill frame[] with one packet. Returns true only if the start bytes and the check code match.
bool readFrame() {
  unsigned long t0 = millis();
  while (millis() - t0 < 2000) {
    if (pmSerial.available() < 1) {
      continue;
    }
    if (pmSerial.read() != 0x42) {
      continue;
    }
    frame[0] = 0x42;
    int got = 1;
    unsigned long t1 = millis();
    while (got < FRAME_LEN && millis() - t1 < 500) {
      if (pmSerial.available() > 0) {
        frame[got] = pmSerial.read();
        got++;
      }
    }
    if (got == FRAME_LEN && frame[1] == 0x4D) {
      uint16_t sum = 0;
      for (int i = 0; i < 30; i++) {
        sum += frame[i];
      }
      uint16_t check = ((uint16_t)frame[30] << 8) | frame[31];
      if (sum == check) {
        return true;
      }
    }
  }
  return false;
}

uint16_t word_at(int i) {
  return ((uint16_t)frame[i] << 8) | frame[i + 1];
}

void setup() {
  Serial.begin(9600);
  pmSerial.begin(9600);
}

void loop() {
  if (readFrame()) {
    Serial.print("PM1.0 ");
    Serial.print(word_at(4));
    Serial.print("  PM2.5 ");
    Serial.print(word_at(6));
    Serial.print("  PM10 ");
    Serial.println(word_at(8));
  } else {
    Serial.println("no valid frame");
  }
  delay(1000);
}
