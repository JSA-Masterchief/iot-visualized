// Floor counter: the BMP388 height above the start point goes up 3 m per floor; each change beeps the buzzer.
// Wiring: BMP388 VIN -> 5V, GND -> GND_1, SCL -> A5, SDA -> A4 (CS and SDO empty)
//         buzzer VCC -> 5V, GND -> GND_2, SIG -> D7
// Libraries: "Adafruit BMP3XX Library"

#include <Wire.h>
#include <Adafruit_BMP3XX.h>

Adafruit_BMP3XX bmp;
const int BUZZER_PIN = 7;
const float FLOOR_M = 3.0;              // height of one storey in metres
float startHeight = 0.0;                // altitude when the board starts
int floorCount = 0;                     // floors above the start

float heightNow() {
  bmp.performReading();
  return bmp.readAltitude(1013.25);     // metres, relative to sea-level pressure
}

void beep() {
  tone(BUZZER_PIN, 2500, 120);
}

void setup() {
  Serial.begin(9600);
  pinMode(BUZZER_PIN, OUTPUT);
  if (!bmp.begin_I2C(0x77)) {
    Serial.println("BMP388 not found: check wiring");
    while (true) {}
  }
  bmp.setPressureOversampling(BMP3_OVERSAMPLING_8X);
  bmp.setIIRFilterCoeff(BMP3_IIR_FILTER_COEFF_3);
  delay(2000);
  float sum = 0.0;
  for (int i = 0; i < 10; i++) {        // average 10 readings as the start height
    sum += heightNow();
    delay(200);
  }
  startHeight = sum / 10.0;
  Serial.println("start height set");
}

void loop() {
  float rel = heightNow() - startHeight;
  int target = (int)floor((rel + FLOOR_M / 2.0) / FLOOR_M);   // change floor when about halfway up
  if (target != floorCount) {
    floorCount = target;
    beep();
  }
  Serial.print("height ");
  Serial.print(rel, 1);
  Serial.print(" m, floor ");
  Serial.println(floorCount);
  delay(500);
}
