// RFID attendance board on an ESP32-S3.
// RC522 over SPI: RST GPIO4, SS GPIO5, MOSI GPIO11, MISO GPIO13, SCK GPIO12.
// Learn button GPIO6 (to GND), green LED GPIO7, red LED GPIO15, buzzer GPIO16, OLED on GPIO10 (SDA) and GPIO9 (SCL).
#include <SPI.h>
#include <Wire.h>
#include <MFRC522.h>
#include <Preferences.h>
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>

const int RST_PIN = 4;
const int SS_PIN = 5;
const int LEARN_PIN = 6;
const int GREEN_LED = 7;
const int RED_LED = 15;
const int BUZZ_PIN = 16;
const int SDA_PIN = 10;
const int SCL_PIN = 9;
const int MAX_CARDS = 10;

MFRC522 reader(SS_PIN, RST_PIN);
Preferences prefs;
Adafruit_SSD1306 display(128, 32, &Wire, -1);
bool learning = false;
String cards[MAX_CARDS];
int cardCount = 0;

String uidText() {
  String s;
  for (byte i = 0; i < reader.uid.size; i++) {
    if (reader.uid.uidByte[i] < 0x10) s += '0';
    s += String(reader.uid.uidByte[i], HEX);
  }
  s.toUpperCase();
  return s;
}

int findCard(const String &id) {
  for (int i = 0; i < cardCount; i++) if (cards[i] == id) return i;
  return -1;
}

void saveCards() {
  prefs.putInt("count", cardCount);
  for (int i = 0; i < cardCount; i++) prefs.putString(("c" + String(i)).c_str(), cards[i]);
}

void loadCards() {
  cardCount = prefs.getInt("count", 0);
  for (int i = 0; i < cardCount; i++) cards[i] = prefs.getString(("c" + String(i)).c_str(), "");
}

void show(const char* top, const String &bottom) {
  display.clearDisplay();
  display.setCursor(0, 0);
  display.println(top);
  display.setCursor(0, 16);
  display.println(bottom);
  display.display();
}

void setup() {
  Serial.begin(115200);
  pinMode(LEARN_PIN, INPUT_PULLUP);
  pinMode(GREEN_LED, OUTPUT);
  pinMode(RED_LED, OUTPUT);
  Wire.begin(SDA_PIN, SCL_PIN);
  display.begin(SSD1306_SWITCHCAPVCC, 0x3C);
  display.setTextColor(SSD1306_WHITE);
  SPI.begin(12, 13, 11, SS_PIN);     // SCK, MISO, MOSI, SS
  reader.PCD_Init();
  prefs.begin("attend", false);
  loadCards();
  show("RFID ready", String(cardCount) + " cards saved");
}

void flash(int led, int freq, int ms) {
  digitalWrite(led, HIGH);
  tone(BUZZ_PIN, freq, ms);
  delay(ms);
  digitalWrite(led, LOW);
}

void loop() {
  static bool lastLearn = HIGH;
  bool learnNow = digitalRead(LEARN_PIN);
  if (lastLearn == HIGH && learnNow == LOW) {        // a press toggles learn mode
    learning = !learning;
    show(learning ? "LEARN MODE" : "RFID ready", learning ? "hold a new card" : String(cardCount) + " cards saved");
    delay(250);
  }
  lastLearn = learnNow;

  if (!reader.PICC_IsNewCardPresent() || !reader.PICC_ReadCardSerial()) return;
  String id = uidText();
  int idx = findCard(id);

  if (learning) {
    if (idx >= 0) {
      show("ALREADY SAVED", id);
      flash(RED_LED, 400, 300);
    } else if (cardCount < MAX_CARDS) {
      cards[cardCount++] = id;
      saveCards();
      show("ADDED", id);
      flash(GREEN_LED, 1500, 150);
    } else {
      show("LIST FULL", "10 cards max");
      flash(RED_LED, 400, 300);
    }
    learning = false;
  } else if (idx >= 0) {
    show("WELCOME", id);
    flash(GREEN_LED, 2200, 120);
  } else {
    show("UNKNOWN CARD", id);
    flash(RED_LED, 300, 400);
  }
  Serial.println(id);
  reader.PICC_HaltA();
  reader.PCD_StopCrypto1();
  delay(800);
}
