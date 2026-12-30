// Countdown timer: the pot sets 0 to 600 seconds; the button starts; the 4-digit display counts down.
// Wiring: pot CCW -> GND_1, wiper -> A0, CW -> 5V; start button on D4 (other leg GND_1)
//         4-digit display (TM1637): VCC -> 5V, GND -> GND_2, CLK -> D2, DIO -> D3
//         buzzer SIG -> D6, VCC -> 5V, GND -> GND_3
// No library: the TM1637 is driven with two pins, as in the 4-digit display sketch.

const int CLK_PIN = 2;
const int DIO_PIN = 3;
const int POT = A0;
const int GO = 4;
const int BEEP = 6;

// Segment patterns for 0 to 9 (bit 0 = segment a, bit 6 = segment g).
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
  digitalWrite(CLK_PIN, LOW);          // ninth clock: the chip acknowledges
  pinMode(DIO_PIN, INPUT);
  bitDelay();
  digitalWrite(CLK_PIN, HIGH);
  bitDelay();
  digitalWrite(CLK_PIN, LOW);
  pinMode(DIO_PIN, OUTPUT);
}

void showNumber(int n) {             // 0 to 9999
  uint8_t d[4] = {DIGIT[(n / 1000) % 10], DIGIT[(n / 100) % 10], DIGIT[(n / 10) % 10], DIGIT[n % 10]};
  tmStart(); tmWriteByte(0x40); tmStop();          // write data, auto address
  tmStart(); tmWriteByte(0xC0);                    // start at digit 0
  for (uint8_t i = 0; i < 4; i++) tmWriteByte(d[i]);
  tmStop();
  tmStart(); tmWriteByte(0x88 | 3); tmStop();      // display on, brightness 3
}

void setup() {
  pinMode(CLK_PIN, OUTPUT);
  pinMode(DIO_PIN, OUTPUT);
  digitalWrite(CLK_PIN, HIGH);
  digitalWrite(DIO_PIN, HIGH);
  pinMode(GO, INPUT_PULLUP);
  pinMode(BEEP, OUTPUT);
}

void loop() {
  int seconds = map(analogRead(POT), 0, 1023, 0, 600);
  showNumber(seconds);
  if (digitalRead(GO) == LOW) {
    delay(30);
    while (digitalRead(GO) == LOW) delay(5);
    for (int left = seconds; left >= 0; left--) {
      showNumber(left);
      delay(1000);
    }
    for (int i = 0; i < 3; i++) {
      tone(BEEP, 2300, 400);
      delay(600);
    }
  }
  delay(100);
}
