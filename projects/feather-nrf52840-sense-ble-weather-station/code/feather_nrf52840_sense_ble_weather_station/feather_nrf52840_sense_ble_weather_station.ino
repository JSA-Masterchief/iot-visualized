// BLE weather station on the Adafruit Feather nRF52840 Sense.
// A BME280 on I2C reads temperature, humidity and pressure. Once a second
// the numbers go to a phone over the BLE UART service and to a 128 x 32
// OLED. The page button (D9) flips the OLED. The mode button (D10) sends
// one line to the phone when pressed. The LED on D5 lights when connected.
#include <Wire.h>
#include <Adafruit_BME280.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include <bluefruit.h>

const int PAGE_BUTTON = 9;
const int MODE_BUTTON = 10;
const int LINK_LED = 5;
const float SEA_LEVEL_HPA = 1013.25;

Adafruit_BME280 bme;
Adafruit_SSD1306 display(128, 32, &Wire, -1);
BLEUart bleuart;

int page = 0;
bool lastPage = HIGH;
bool lastMode = HIGH;
bool streaming = true;
unsigned long lastSend = 0;

void startBle() {
  Bluefruit.begin();
  Bluefruit.setName("Weather Station");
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

void drawScreen(float tempC, float humid, float hpa, float alt) {
  display.clearDisplay();
  display.setTextColor(SSD1306_WHITE);
  display.setTextSize(1);
  display.setCursor(0, 0);
  if (page == 0) {
    display.print("TEMP ");
    display.print(tempC, 1);
    display.println(" C");
    display.print("HUMID ");
    display.print(humid, 0);
    display.println(" %");
  } else {
    display.print("PRESS ");
    display.print(hpa, 1);
    display.println(" hPa");
    display.print("ALT ");
    display.print(alt, 0);
    display.println(" m");
  }
  display.display();
}

void setup() {
  Serial.begin(115200);
  pinMode(PAGE_BUTTON, INPUT_PULLUP);
  pinMode(MODE_BUTTON, INPUT_PULLUP);
  pinMode(LINK_LED, OUTPUT);

  Wire.begin();
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  bme.begin(0x77);
  startBle();
}

void loop() {
  bool pageBtn = digitalRead(PAGE_BUTTON);
  if (pageBtn == LOW && lastPage == HIGH) {
    page = 1 - page;
    delay(30);
  }
  lastPage = pageBtn;

  bool modeBtn = digitalRead(MODE_BUTTON);
  if (modeBtn == LOW && lastMode == HIGH) {
    streaming = !streaming;                  // pause or resume the phone stream
    delay(30);
  }
  lastMode = modeBtn;

  digitalWrite(LINK_LED, Bluefruit.connected() ? HIGH : LOW);

  if (millis() - lastSend >= 1000) {
    lastSend = millis();
    float tempC = bme.readTemperature();
    float humid = bme.readHumidity();
    float hpa = bme.readPressure() / 100.0;
    float alt = bme.readAltitude(SEA_LEVEL_HPA);

    drawScreen(tempC, humid, hpa, alt);

    if (streaming && bleuart.notifyEnabled()) {
      bleuart.print("T ");
      bleuart.print(tempC, 1);
      bleuart.print(" H ");
      bleuart.print(humid, 0);
      bleuart.print(" P ");
      bleuart.println(hpa, 0);
    }
  }
  delay(10);
}
