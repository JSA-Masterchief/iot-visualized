// Plant monitor on the Adafruit ItsyBitsy nRF52840 Express.
// A capacitive soil probe on A0 and a BH1750 on I2C report over the BLE UART
// service once a second. When the soil is below 30 % in daylight, the pump
// LED on D9 runs for 8 seconds, then waits 10 minutes. The water button on
// D7 runs it by hand. The status LED on D13 blinks while a phone is connected.
#include <Wire.h>
#include <BH1750.h>
#include <bluefruit.h>

const int SOIL_PIN = A0;
const int PUMP_PIN = 9;
const int WATER_BUTTON = 7;
const int STATUS_PIN = 13;

const int SOIL_DRY = 520;        // calibrate: raw reading in dry air
const int SOIL_WET = 260;        // calibrate: raw reading in water
const int DRY_PERCENT = 30;
const float DAYLIGHT_LUX = 200;
const unsigned long PUMP_MS = 8000;
const unsigned long COOLDOWN_MS = 600000;
const unsigned long REPORT_MS = 1000;

BH1750 lightMeter;
BLEUart bleuart;

bool pumping = false;
unsigned long pumpStart = 0;
unsigned long lastWater = 0;
bool haveWatered = false;
bool lastButton = HIGH;
unsigned long lastReport = 0;
bool blinkOn = false;

int soilPercent() {
  long sum = 0;
  for (int i = 0; i < 8; i++) {
    sum += analogRead(SOIL_PIN);
    delay(5);
  }
  int raw = sum / 8;
  return constrain(map(raw, SOIL_DRY, SOIL_WET, 0, 100), 0, 100);
}

void startPump() {
  pumping = true;
  pumpStart = millis();
  digitalWrite(PUMP_PIN, HIGH);
  lastWater = millis();
  haveWatered = true;
}

void startBle() {
  Bluefruit.begin();
  Bluefruit.setName("Plant Monitor");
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
  pinMode(PUMP_PIN, OUTPUT);
  pinMode(WATER_BUTTON, INPUT_PULLUP);
  pinMode(STATUS_PIN, OUTPUT);

  Wire.begin();
  lightMeter.begin(BH1750::CONTINUOUS_HIGH_RES_MODE);
  startBle();
}

void loop() {
  bool button = digitalRead(WATER_BUTTON);
  if (button == LOW && lastButton == HIGH && !pumping) {
    startPump();
    delay(30);
  }
  lastButton = button;

  if (pumping && millis() - pumpStart >= PUMP_MS) {
    pumping = false;
    digitalWrite(PUMP_PIN, LOW);
  }

  if (millis() - lastReport >= REPORT_MS) {
    lastReport = millis();
    int soil = soilPercent();
    float lux = lightMeter.readLightLevel();

    bool cooled = !haveWatered || (millis() - lastWater >= COOLDOWN_MS);
    if (!pumping && cooled && soil < DRY_PERCENT && lux > DAYLIGHT_LUX) {
      startPump();
    }

    Serial.print("soil ");
    Serial.print(soil);
    Serial.print(" %  lux ");
    Serial.println(lux, 0);

    if (bleuart.notifyEnabled()) {
      bleuart.print("soil ");
      bleuart.print(soil);
      bleuart.print(" % lux ");
      bleuart.println(lux, 0);
    }
  }

  blinkOn = !blinkOn;
  digitalWrite(STATUS_PIN, (Bluefruit.connected() && blinkOn) ? HIGH : LOW);
  delay(20);
}
