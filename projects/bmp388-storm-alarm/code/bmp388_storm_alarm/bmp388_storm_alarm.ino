// Storm alarm: a BMP388 reads air pressure every 10 s. A fall of 1.5 hPa within 30 minutes sets off the buzzer and LED.
// Wiring: BMP388 VIN -> 5V, GND -> GND_1, SCL -> SCL, SDA -> SDA (CS and SDO empty)
//         Grove buzzer VCC -> 5V, GND -> GND_1, SIG -> D6
//         LED anode -> D8 through 220 Ohm, cathode -> GND_2
// Libraries: "Adafruit BMP3XX Library"

#include <Wire.h>
#include <Adafruit_BMP3XX.h>

Adafruit_BMP3XX bmp;

const int BUZZER_PIN = 6;
const int LED_PIN = 8;
const int SAMPLES = 180;               // one reading every 10 s for 30 minutes
const float DROP_HPA = 1.5;            // a fall this big inside the window is a storm warning

float history[SAMPLES];
int nextSlot = 0;
bool windowFull = false;

void setup() {
  Serial.begin(9600);
  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(LED_PIN, OUTPUT);
  if (!bmp.begin_I2C(0x77)) {          // 0x76 if the ADDR jumper is shorted
    Serial.println("BMP388 not found: check wiring");
    while (true) {}
  }
  bmp.setPressureOversampling(BMP3_OVERSAMPLING_8X);
  bmp.setIIRFilterCoeff(BMP3_IIR_FILTER_COEFF_3);
}

void loop() {
  if (!bmp.performReading()) {
    Serial.println("read failed");
    delay(10000);
    return;
  }
  float hPa = bmp.pressure / 100.0;    // Pa to hPa

  history[nextSlot] = hPa;
  nextSlot = (nextSlot + 1) % SAMPLES;
  if (nextSlot == 0) windowFull = true;

  bool storm = false;
  Serial.print(hPa, 1);
  if (windowFull) {
    float oldest = history[nextSlot];  // the slot about to be overwritten holds the oldest reading
    float fall = oldest - hPa;
    storm = fall >= DROP_HPA;
    Serial.print(" hPa, change over 30 min: ");
    Serial.print(-fall, 2);
    Serial.println(storm ? " STORM WARNING" : "");
  } else {
    Serial.println(" hPa, collecting");
  }

  digitalWrite(LED_PIN, storm ? HIGH : LOW);
  digitalWrite(BUZZER_PIN, storm ? HIGH : LOW);
  delay(10000);
}
