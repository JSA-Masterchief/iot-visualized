// Ping-pong scoreboard: player 1 on the left two digits, player 2 on the right two.
// Wiring: 4-digit display (TM1637): VCC -> 5V, GND -> GND_1, CLK -> D2, DIO -> D3
//         player 1 button D4, player 2 button D5, reset button D6 (other legs to GND_2)
// No library: the TM1637 is driven with two pins, as in the 4-digit display sketch.

const int CLK_PIN = 2;
const int DIO_PIN = 3;
const int P1 = 4;
const int P2 = 5;
const int RESET = 6;
int score1 = 0;
int score2 = 0;

const uint8_t DIGIT[10] = {0x3F, 0x06, 0x5B, 0x4F, 0x66, 0x6D, 0x7D, 0x07, 0x7F, 0x6F};

void bitDelay() {
  delayMicroseconds(5);
}

void tmStart() {
  digitalWrite(CLK_PIN, HIGH);
  digitalWrite(DIO_PIN, HIGH);
  bitDelay();
  digitalWrite(DIO_PIN, LOW);
  bitDelay();
  digitalWrite(CLK_PIN, LOW);
}

void tmStop() {
  digitalWrite(CLK_PIN, LOW);
  digitalWrite(DIO_PIN, LOW);
  bitDelay();
  digitalWrite(CLK_PIN, HIGH);
  bitDelay();
  digitalWrite(DIO_PIN, HIGH);
  bitDelay();
}

void tmWriteByte(uint8_t b) {
  for (uint8_t i = 0; i < 8; i++) {
    digitalWrite(CLK_PIN, LOW);
    digitalWrite(DIO_PIN, (b >> i) & 1);
    bitDelay();
    digitalWrite(CLK_PIN, HIGH);
    bitDelay();
  }
  digitalWrite(CLK_PIN, LOW);
  pinMode(DIO_PIN, INPUT);
  bitDelay();
  digitalWrite(CLK_PIN, HIGH);
  bitDelay();
  digitalWrite(CLK_PIN, LOW);
  pinMode(DIO_PIN, OUTPUT);
}

void showNumber(int n) {
  uint8_t d[4] = {DIGIT[(n / 1000) % 10], DIGIT[(n / 100) % 10], DIGIT[(n / 10) % 10], DIGIT[n % 10]};
  tmStart(); tmWriteByte(0x40); tmStop();
  tmStart(); tmWriteByte(0xC0);
  for (uint8_t i = 0; i < 4; i++) tmWriteByte(d[i]);
  tmStop();
  tmStart(); tmWriteByte(0x88 | 3); tmStop();
}

void showScore() {
  showNumber(score1 * 100 + score2);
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
  pinMode(CLK_PIN, OUTPUT);
  pinMode(DIO_PIN, OUTPUT);
  digitalWrite(CLK_PIN, HIGH);
  digitalWrite(DIO_PIN, HIGH);
  pinMode(P1, INPUT_PULLUP);
  pinMode(P2, INPUT_PULLUP);
  pinMode(RESET, INPUT_PULLUP);
  showScore();
}

void loop() {
  if (pressed(P1)) score1 = (score1 + 1) % 100;
  if (pressed(P2)) score2 = (score2 + 1) % 100;
  if (pressed(RESET)) {
    score1 = 0;
    score2 = 0;
  }
  showScore();
  delay(20);
}
