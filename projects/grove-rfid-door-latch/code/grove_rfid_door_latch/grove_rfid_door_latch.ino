// RFID door latch: Grove 125 kHz reader TX on D2 (SoftwareSerial), latch servo D9, buzzer D12,
// LED D13, 16x2 LCD on I2C (0x27).
// Paste the hex of your card into GOOD_CARD. While it says PASTE the sketch is in learn mode.

#include <SoftwareSerial.h>
#include <Servo.h>
#include <Wire.h>
#include <LiquidCrystal_I2C.h>

SoftwareSerial reader(2, 3);      // RX = D2 (reader TX); D3 is unused
Servo latch;
LiquidCrystal_I2C lcd(0x27, 16, 2);

const int PIN_SERVO = 9;
const int PIN_BUZZ = 12;
const int PIN_LED = 13;

const int LOCKED_ANGLE = 0;
const int OPEN_ANGLE = 90;
const unsigned long OPEN_MS = 5000UL;

const char GOOD_CARD[] = "PASTE_HEX_FROM_SERIAL_HERE";   // your card's frame, as printed in learn mode

char frame[64];
int frameLen = 0;
bool learnMode = false;

// Build a hex string from every byte of a frame, e.g. "02 31 0A ...".
void printFrameHex() {
  for (int i = 0; i < frameLen; i++) {
    if ((unsigned char)frame[i] < 16) Serial.print('0');
    Serial.print((unsigned char)frame[i], HEX);
    Serial.print(' ');
  }
  Serial.println();
}

// Read one card. A card's bytes arrive in a burst: when the line goes quiet for 60 ms, the card is done.
bool readCard() {
  frameLen = 0;
  unsigned long lastByte = 0;
  bool gotSome = false;
  while (true) {
    if (reader.available()) {
      if (frameLen < (int)sizeof(frame)) frame[frameLen++] = reader.read();
      else reader.read();
      lastByte = millis();
      gotSome = true;
    } else if (gotSome && millis() - lastByte > 60) {
      return true;
    } else if (!gotSome && millis() - lastByte > 2000) {
      return false;
    }
  }
}

// Compare the frame with the card you recorded, byte for byte, as hex.
bool isGoodCard() {
  char hex[3];
  int pos = 0;
  for (int i = 0; i < frameLen; i++) {
    sprintf(hex, "%02X", (unsigned char)frame[i]);
    if (GOOD_CARD[pos] != hex[0] || GOOD_CARD[pos + 1] != hex[1]) return false;
    pos += 2;
    if (GOOD_CARD[pos] == ' ') pos++;
  }
  while (GOOD_CARD[pos] == ' ') pos++;   // a trailing space from the printed line is fine
  return GOOD_CARD[pos] == '\0';
}

void beep(int ms) {
  digitalWrite(PIN_BUZZ, HIGH);
  delay(ms);
  digitalWrite(PIN_BUZZ, LOW);
}

void setup() {
  pinMode(PIN_BUZZ, OUTPUT);
  pinMode(PIN_LED, OUTPUT);
  digitalWrite(PIN_BUZZ, LOW);
  digitalWrite(PIN_LED, LOW);

  Serial.begin(9600);
  reader.begin(9600);
  latch.attach(PIN_SERVO);
  latch.write(LOCKED_ANGLE);

  lcd.init();
  lcd.backlight();
  learnMode = (GOOD_CARD[0] == 'P');
  lcd.print(learnMode ? "LEARN MODE" : "READY");
  lcd.setCursor(0, 1);
  lcd.print(learnMode ? "hold a card up" : "hold a card up  ");
  Serial.println(learnMode ? "Learn mode: copy the line below into GOOD_CARD." : "Door ready.");
}

void loop() {
  if (!readCard()) return;               // no card within 2 seconds

  if (learnMode) {
    Serial.print("card: ");
    printFrameHex();
    lcd.setCursor(0, 0);
    lcd.print("card read       ");
    beep(60);
    return;
  }

  if (isGoodCard()) {
    lcd.setCursor(0, 0);
    lcd.print("ACCESS OK       ");
    lcd.setCursor(0, 1);
    lcd.print("door open       ");
    digitalWrite(PIN_LED, HIGH);
    latch.write(OPEN_ANGLE);
    beep(60);
    delay(OPEN_MS);
    latch.write(LOCKED_ANGLE);
    digitalWrite(PIN_LED, LOW);
    lcd.setCursor(0, 0);
    lcd.print("READY           ");
    lcd.setCursor(0, 1);
    lcd.print("hold a card up  ");
  } else {
    lcd.setCursor(0, 0);
    lcd.print("DENIED          ");
    lcd.setCursor(0, 1);
    lcd.print("not a known card");
    beep(600);
    delay(1500);
    lcd.setCursor(0, 0);
    lcd.print("READY           ");
    lcd.setCursor(0, 1);
    lcd.print("hold a card up  ");
  }
}
