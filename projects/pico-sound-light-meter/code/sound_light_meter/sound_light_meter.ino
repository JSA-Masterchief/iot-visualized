// Sound and light meter on the Pico. Sound sensor on ADC0 (GP26). BH1750 and a
// 24-bar LED display share I2C0 (SDA GP4, SCL GP5). Button on GP14 flips the bar
// between light and noise. Buzzer on GP15 beeps when the room is loud.
#include <Wire.h>
#include <BH1750.h>
#include <Adafruit_GFX.h>
#include <Adafruit_LEDBackpack.h>

const int SOUND_PIN = 26;
const int BUTTON_PIN = 14;
const int BUZZER_PIN = 15;
const int QUIET_RAW = 200;     // calibrate: reading in a quiet room (12-bit ADC)
const int LOUD_RAW = 1400;     // calibrate: reading when you clap or talk loudly
const int NOISE_WARN = 18;     // bars lit before the buzzer sounds (of 24)
const float LUX_FULL = 1000.0;

BH1750 lightMeter;
Adafruit_24bargraph bar;
bool showNoise = false;
bool lastButton = HIGH;

int noiseBars() {
  long sum = 0;
  for (int i = 0; i < 16; i++) sum += analogRead(SOUND_PIN);
  int raw = sum / 16;
  return constrain(map(raw, QUIET_RAW, LOUD_RAW, 0, 24), 0, 24);
}

void drawBars(int lit, bool warn) {
  for (int i = 0; i < 24; i++) {
    uint8_t c;
    if (i >= lit) c = LED_OFF;
    else if (warn && i >= NOISE_WARN) c = LED_RED;
    else if (i < 12) c = LED_GREEN;
    else c = LED_YELLOW;
    bar.setBar(i, c);
  }
  bar.writeDisplay();
}

void setup() {
  pinMode(BUTTON_PIN, INPUT_PULLUP);
  pinMode(BUZZER_PIN, OUTPUT);
  digitalWrite(BUZZER_PIN, LOW);
  analogReadResolution(12);

  Serial.begin(115200);
  Wire.setSDA(4);
  Wire.setSCL(5);
  Wire.begin();
  lightMeter.begin(BH1750::CONTINUOUS_HIGH_RES_MODE);
  bar.begin(0x70);
}

void loop() {
  bool b = digitalRead(BUTTON_PIN);
  if (lastButton == HIGH && b == LOW) {
    showNoise = !showNoise;
    delay(30);
  }
  lastButton = b;

  float lux = lightMeter.readLightLevel();
  int noise = noiseBars();
  bool loud = noise >= NOISE_WARN;
  digitalWrite(BUZZER_PIN, loud ? HIGH : LOW);

  if (showNoise) {
    drawBars(noise, loud);
  } else {
    int lit = constrain((int)(lux / LUX_FULL * 24.0), 0, 24);
    drawBars(lit, false);
  }

  Serial.print("lux ");
  Serial.print(lux, 0);
  Serial.print("  noise bars ");
  Serial.println(noise);
  delay(100);
}
