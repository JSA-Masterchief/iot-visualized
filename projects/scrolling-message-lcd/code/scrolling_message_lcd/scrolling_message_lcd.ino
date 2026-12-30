// Scrolling message board: two buttons choose a message; long text scrolls on the top row.
// Wiring: next button on D6, previous on D7 (other legs to GND_2)
//         LCD + contrast pot as in the squeeze meter project
// Library: LiquidCrystal

#include <LiquidCrystal.h>

LiquidCrystal lcd(12, 11, 5, 4, 3, 2);
const int NEXT = 6;
const int PREV = 7;
const char* MESSAGES[3] = {
  "Hello!",
  "The LCD scrolls text that is longer than the screen.",
  "Press next or previous to change the message.",
};
int current = 0;

void show(int index) {
  lcd.clear();
  String text = MESSAGES[index];
  lcd.setCursor(0, 0);
  if (text.length() <= 16) {
    lcd.print(text);
  } else {
    lcd.print(text.substring(0, 16));
  }
  lcd.setCursor(0, 1);
  lcd.print("message ");
  lcd.print(index + 1);
  lcd.print("/3");
}

bool pressed(int pin) {
  if (digitalRead(pin) == LOW) {
    delay(30);
    while (digitalRead(pin) == LOW) delay(10);
    return true;
  }
  return false;
}

void setup() {
  pinMode(NEXT, INPUT_PULLUP);
  pinMode(PREV, INPUT_PULLUP);
  lcd.begin(16, 2);
  show(current);
}

void loop() {
  if (pressed(NEXT)) {
    current = (current + 1) % 3;
    show(current);
  }
  if (pressed(PREV)) {
    current = (current + 2) % 3;
    show(current);
  }
  // scroll a long message across the top row
  String text = MESSAGES[current];
  if (text.length() > 16) {
    for (int start = 0; start <= (int)text.length() - 16; start++) {
      lcd.setCursor(0, 0);
      lcd.print(text.substring(start, start + 16));
      delay(300);
      if (digitalRead(NEXT) == LOW || digitalRead(PREV) == LOW) break;
    }
    delay(500);
    show(current);
  }
  delay(50);
}
