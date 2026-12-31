// Bluetooth LED remote on the Adafruit Feather nRF52840 Sense.
// A phone sends 1, 2 or 0 over the BLE UART service to control two LEDs.
// The button on D9 toggles the red LED and reports the press.
#include <bluefruit.h>

const int RED_PIN = 5;
const int GREEN_PIN = 6;
const int BUTTON_PIN = 9;

BLEUart bleuart;
bool lastButton = HIGH;

void startBle() {
  Bluefruit.begin();
  Bluefruit.setName("Feather Remote");
  bleuart.begin();

  Bluefruit.Advertising.addFlags(BLE_GAP_ADV_FLAGS_LE_ONLY_GENERAL_DISC_MODE);
  Bluefruit.Advertising.addTxPower();
  Bluefruit.Advertising.addService(bleuart);
  Bluefruit.ScanResponse.addName();
  Bluefruit.Advertising.restartOnDisconnect(true);
  Bluefruit.Advertising.setInterval(32, 244);
  Bluefruit.Advertising.setFastTimeout(30);
  Bluefruit.Advertising.start(0);
}

void setup() {
  Serial.begin(115200);
  pinMode(RED_PIN, OUTPUT);
  pinMode(GREEN_PIN, OUTPUT);
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  startBle();
}

void loop() {
  if (bleuart.available()) {
    char c = bleuart.read();
    if (c == '1') {
      digitalWrite(RED_PIN, HIGH);
      bleuart.println("OK red on");
    } else if (c == '2') {
      digitalWrite(GREEN_PIN, HIGH);
      bleuart.println("OK green on");
    } else if (c == '0') {
      digitalWrite(RED_PIN, LOW);
      digitalWrite(GREEN_PIN, LOW);
      bleuart.println("OK all off");
    }
  }

  bool button = digitalRead(BUTTON_PIN);
  if (button == LOW && lastButton == HIGH) {
    digitalWrite(RED_PIN, !digitalRead(RED_PIN));
    bleuart.println("button");
    delay(30);
  }
  lastButton = button;
}
