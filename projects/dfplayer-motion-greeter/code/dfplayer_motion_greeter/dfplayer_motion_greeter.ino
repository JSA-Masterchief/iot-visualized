// Motion-triggered MP3 greeting: a PIR sensor starts track 001 of folder 01 on a DFPlayer Mini.
// Wiring: DFPlayer P1 -> 5V, P7 -> GND_1, P2 (RX) -> D11 through 1 kOhm, P3 (TX) -> D10
//         speaker -> P8 (SPK1) and P6 (SPK2)
//         PIR VCC -> 5V, GND -> GND_2, SIG -> D2
// Libraries: "DFRobotDFPlayerMini"  (SoftwareSerial ships with the IDE)

#include <SoftwareSerial.h>
#include <DFRobotDFPlayerMini.h>

SoftwareSerial mySerial(10, 11);       // RX (from the DFPlayer's TX), TX (to the DFPlayer's RX)
DFRobotDFPlayerMini player;
const int PIR_PIN = 2;
bool lastMotion = false;
unsigned long lastPlay = 0;

void setup() {
  Serial.begin(9600);
  mySerial.begin(9600);
  pinMode(PIR_PIN, INPUT);
  if (!player.begin(mySerial)) {
    Serial.println("DFPlayer not found: check wiring and the SD card");
    while (true) {}
  }
  player.volume(20);                   // 0 to 30
}

void loop() {
  bool motion = digitalRead(PIR_PIN) == HIGH;
  if (motion && !lastMotion && millis() - lastPlay > 8000) {
    player.playFolder(1, 1);           // folder 01, file 001.mp3
    lastPlay = millis();
    Serial.println("motion: playing 001.mp3");
  }
  lastMotion = motion;
  delay(50);
}
