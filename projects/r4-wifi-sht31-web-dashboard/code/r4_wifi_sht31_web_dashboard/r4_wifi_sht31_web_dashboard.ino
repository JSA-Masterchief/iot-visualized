// Climate dashboard: an SHT31 on SDA and SCL feeds a 16x2 LCD and a web page on Wi-Fi.
// The button (D8) switches the LCD between readings and the board's address.
// D9 warns above HOT_C. The web page refreshes itself every 5 seconds.
#include <WiFiS3.h>
#include <Wire.h>
#include <LiquidCrystal.h>

const char WIFI_SSID[] = "YOUR_NETWORK";
const char WIFI_PASS[] = "YOUR_PASSWORD";
const byte SHT_ADDR = 0x44;
const float HOT_C = 28.0;
const byte VIEW_BTN = 8;
const byte WARN_LED = 9;

LiquidCrystal lcd(7, 6, 5, 4, 3, 2);
WiFiServer server(80);
float tempC = 0, humPct = 0, hotPeak = -100;
bool showAddress = false;
int lastBtn = HIGH;
unsigned long lastRead = 0;

bool readSht() {
  Wire.beginTransmission(SHT_ADDR);
  Wire.write(0x2C);
  Wire.write(0x06);
  if (Wire.endTransmission() != 0) return false;
  delay(20);
  if (Wire.requestFrom(SHT_ADDR, (byte)6) != 6) return false;
  uint8_t d[6];
  for (byte i = 0; i < 6; i++) d[i] = Wire.read();
  uint16_t rawT = ((uint16_t)d[0] << 8) | d[1];
  uint16_t rawH = ((uint16_t)d[3] << 8) | d[4];
  tempC = -45.0 + 175.0 * rawT / 65535.0;
  humPct = 100.0 * rawH / 65535.0;
  if (tempC > hotPeak) hotPeak = tempC;
  return true;
}

void showLcd() {
  lcd.clear();
  lcd.setCursor(0, 0);
  if (showAddress) {
    lcd.print(WiFi.localIP());
  } else {
    lcd.print("T ");
    lcd.print(tempC, 1);
    lcd.print(" H ");
    lcd.print(humPct, 0);
    lcd.print("%");
    lcd.setCursor(0, 1);
    lcd.print("Peak ");
    lcd.print(hotPeak, 1);
  }
}

void sendPage(WiFiClient &client) {
  client.println("HTTP/1.1 200 OK");
  client.println("Content-Type: text/html");
  client.println("Connection: close");
  client.println();
  client.println("<!DOCTYPE html><html><head><meta name='viewport' content='width=device-width'>");
  client.println("<meta http-equiv='refresh' content='5'><title>Climate</title></head>");
  client.println("<body style='font-family:sans-serif;text-align:center'><h1>Climate</h1>");
  client.print("<p>Temperature <b>");
  client.print(tempC, 1);
  client.println(" C</b></p>");
  client.print("<p>Humidity <b>");
  client.print(humPct, 0);
  client.println(" %</b></p>");
  client.print("<p>Highest since start: ");
  client.print(hotPeak, 1);
  client.println(" C</p></body></html>");
}

void setup() {
  pinMode(VIEW_BTN, INPUT_PULLUP);
  pinMode(WARN_LED, OUTPUT);
  lcd.begin(16, 2);
  lcd.print("Connecting...");
  Wire.begin();
  WiFi.begin(WIFI_SSID, WIFI_PASS);
  while (WiFi.status() != WL_CONNECTED) delay(500);
  server.begin();
  readSht();
  showLcd();
}

void loop() {
  if (millis() - lastRead >= 2000) {
    if (readSht()) {
      digitalWrite(WARN_LED, tempC > HOT_C ? HIGH : LOW);
    }
    showLcd();
    lastRead = millis();
  }

  int b = digitalRead(VIEW_BTN);
  if (lastBtn == HIGH && b == LOW) {
    showAddress = !showAddress;
    showLcd();
    delay(200);
  }
  lastBtn = b;

  WiFiClient client = server.available();
  if (client) {
    client.readStringUntil('\r');
    sendPage(client);
    delay(1);
    client.stop();
  }
}
