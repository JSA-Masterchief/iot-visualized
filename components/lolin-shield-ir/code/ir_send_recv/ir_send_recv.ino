// Send an NEC code every two seconds from the IR LEDs, and print any code the receiver sees.
// Send driver: D3 (GPIO0). Receiver: D4 (GPIO2). These are the shield's default pins (page and schematic).
// Needs the IRremoteESP8266 library from the Arduino Library Manager.
#include <IRremoteESP8266.h>
#include <IRsend.h>
#include <IRrecv.h>
#include <IRutils.h>

const uint16_t kIrSendPin = 0;      // D3 (GPIO0)
const uint16_t kIrRecvPin = 2;      // D4 (GPIO2)

IRsend irsend(kIrSendPin);
IRrecv irrecv(kIrRecvPin);
decode_results results;
unsigned long lastSend = 0;

void setup() {
  Serial.begin(115200);
  irsend.begin();
  irrecv.enableIRIn();
}

void loop() {
  if (irrecv.decode(&results)) {
    Serial.println(resultToHumanReadableBasic(&results));
    irrecv.resume();
  }
  if (millis() - lastSend > 2000) {
    lastSend = millis();
    irsend.sendNEC(0x20DF10EF, 32);
  }
}
