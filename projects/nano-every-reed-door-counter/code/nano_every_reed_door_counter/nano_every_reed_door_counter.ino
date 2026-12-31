// Door opening counter. The reed switch on D2 goes to MAGNET_NEAR when the magnet is close.
// Each time the magnet moves away the count goes up. The count is saved to EEPROM.
#include <EEPROM.h>
#include <LiquidCrystal.h>

LiquidCrystal lcd(9, 10, 11, 12, A0, A1);
const byte REED_PIN = 2;
const int MAGNET_NEAR = LOW;      // set this to the level you read with the magnet close
const int EEPROM_ADDR = 0;

unsigned long openings = 0;
unsigned long lastOpenMs = 0;
int lastLevel = -1;
unsigned long lastShow = 0;

void setup() {
  Serial.begin(9600);
  pinMode(REED_PIN, INPUT_PULLUP);
  EEPROM.get(EEPROM_ADDR, openings);
  if (openings == 0xFFFFFFFFUL) openings = 0;   // blank EEPROM
  lcd.begin(16, 2);
  lastLevel = digitalRead(REED_PIN);
}

void showScreen() {
  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("Openings: ");
  lcd.print(openings);
  lcd.setCursor(0, 1);
  if (lastOpenMs == 0) {
    lcd.print("Not opened yet");
  } else {
    lcd.print("Last ");
    lcd.print((millis() - lastOpenMs) / 60000UL);
    lcd.print(" min ago");
  }
}

void loop() {
  int level = digitalRead(REED_PIN);
  Serial.println(level);

  // Magnet was near and is now away: that is one opening.
  if (lastLevel == MAGNET_NEAR && level != MAGNET_NEAR) {
    openings++;
    lastOpenMs = millis();
    EEPROM.put(EEPROM_ADDR, openings);
    delay(300);                    // ignore switch bounce
    level = digitalRead(REED_PIN);
  }
  lastLevel = level;

  if (millis() - lastShow >= 1000) {
    showScreen();
    lastShow = millis();
  }
  delay(20);
}
