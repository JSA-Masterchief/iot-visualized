// Type with a remote: the TSOP38238 reads IR codes and the Leonardo types a letter for each one.
// Fill the CODES table with the hex codes your remote prints in the Serial Monitor.
#include <IRremote.hpp>
#include <Keyboard.h>

const byte IR_PIN = 2;
const byte LED_PIN = 3;

struct Mapping {
  uint32_t code;
  char letter;
};
// Example entries: replace the codes with the ones your remote prints.
Mapping CODES[] = {
  {0x00000000, 'a'},
  {0x00000001, 'b'},
  {0x00000002, 'c'},
};
const int NUM_CODES = sizeof(CODES) / sizeof(CODES[0]);

void setup() {
  pinMode(LED_PIN, OUTPUT);
  Serial.begin(115200);
  IrReceiver.begin(IR_PIN, false);       // false: no LED feedback on pin 3
  Keyboard.begin();
  Serial.println("Ready. Press a remote button.");
}

void loop() {
  if (!IrReceiver.decode()) return;
  uint32_t code = IrReceiver.decodedIRData.decodedRawData;
  bool repeat = (IrReceiver.decodedIRData.flags & IRDATA_FLAGS_IS_REPEAT) != 0;
  IrReceiver.resume();
  if (repeat) return;                     // a held button sends repeats: ignore them

  Serial.print("code 0x");
  Serial.println(code, HEX);
  digitalWrite(LED_PIN, HIGH);

  for (int i = 0; i < NUM_CODES; i++) {
    if (CODES[i].code == code) {
      Keyboard.print(CODES[i].letter);
      break;
    }
  }
  digitalWrite(LED_PIN, LOW);
}
