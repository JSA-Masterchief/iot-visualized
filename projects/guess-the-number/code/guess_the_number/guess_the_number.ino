// Guess the number: turn the pot to a guess (1 to 100) and press the button to check it.
// Wiring: pot CCW -> GND_1, wiper -> A0, CW -> 5V; submit button on D6 (other leg GND_2)
//         LCD + contrast pot as in the squeeze meter project
// Library: LiquidCrystal

#include <LiquidCrystal.h>

LiquidCrystal lcd(12, 11, 5, 4, 3, 2);
const int POT = A0;
const int SUBMIT = 6;
int secret = 0;
int tries = 0;

int currentGuess() {
  return map(analogRead(POT), 0, 1023, 1, 100);
}

void newGame() {
  secret = random(1, 101);
  tries = 0;
  lcd.clear();
  lcd.setCursor(0, 0);
  lcd.print("Guess 1 to 100");
}

void setup() {
  pinMode(SUBMIT, INPUT_PULLUP);
  randomSeed(analogRead(A5));
  lcd.begin(16, 2);
  newGame();
}

void loop() {
  int g = currentGuess();
  lcd.setCursor(0, 1);
  lcd.print("Your guess: ");
  lcd.print(g);
  lcd.print("   ");

  if (digitalRead(SUBMIT) == LOW) {
    delay(30);
    tries++;
    lcd.setCursor(0, 0);
    if (g < secret) {
      lcd.print("Too low         ");
    } else if (g > secret) {
      lcd.print("Too high        ");
    } else {
      lcd.print("Got it in ");
      lcd.print(tries);
      lcd.print("!  ");
      delay(4000);
      newGame();
    }
    while (digitalRead(SUBMIT) == LOW) delay(10);   // wait for release
  }
  delay(100);
}
