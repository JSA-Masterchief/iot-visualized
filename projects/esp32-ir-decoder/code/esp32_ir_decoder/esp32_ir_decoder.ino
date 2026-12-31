// Infrared remote decoder on an ESP32 DevKitC, with the IRremote library (version 4).
// TSOP38238 OUT on GPIO17. LED on GPIO14 lights when TARGET_CMD is received.

#include <IRremote.hpp>

const int IR_PIN = 17;
const int LED_PIN = 14;
const uint8_t TARGET_CMD = 0x00;    // set this to the command you want to use

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  IrReceiver.begin(IR_PIN, DISABLE_LED_FEEDBACK);
  Serial.println("IR decoder ready. Press a remote button.");
}

void loop() {
  if (IrReceiver.decode()) {
    Serial.print("protocol: ");
    Serial.print(getProtocolString(IrReceiver.decodedIRData.protocol));
    Serial.print("  address: 0x");
    Serial.print(IrReceiver.decodedIRData.address, HEX);
    Serial.print("  command: 0x");
    Serial.println(IrReceiver.decodedIRData.command, HEX);

    bool hit = IrReceiver.decodedIRData.command == TARGET_CMD;
    digitalWrite(LED_PIN, hit ? HIGH : LOW);

    IrReceiver.resume();              // ready for the next code
  }
}
