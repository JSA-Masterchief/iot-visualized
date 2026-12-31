// Keypad digits on a red 8x8 LED matrix (Grove, HT16K33 driver) over I2C.
// Digits 0-9 type into a two-digit display. * clears, # shows a smiley.
#include <Wire.h>
#include <Keypad.h>

const byte ROWS = 4;
const byte COLS = 3;
char keymap[ROWS][COLS] = {
  {'1', '2', '3'},
  {'4', '5', '6'},
  {'7', '8', '9'},
  {'*', '0', '#'}
};
byte rowPins[ROWS] = {22, 23, 24, 25};
byte colPins[COLS] = {26, 27, 28};
Keypad pad = Keypad(makeKeymap(keymap), rowPins, colPins, ROWS, COLS);

const byte BEEP_PIN = 29;
const byte MATRIX_ADDR = 0x70;

// 3x5 digit font: each row is 3 bits, leftmost bit first.
const byte FONT[10][5] = {
  {0b111, 0b101, 0b101, 0b101, 0b111},  // 0
  {0b010, 0b110, 0b010, 0b010, 0b111},  // 1
  {0b111, 0b001, 0b111, 0b100, 0b111},  // 2
  {0b111, 0b001, 0b111, 0b001, 0b111},  // 3
  {0b101, 0b101, 0b111, 0b001, 0b001},  // 4
  {0b111, 0b100, 0b111, 0b001, 0b111},  // 5
  {0b111, 0b100, 0b111, 0b101, 0b111},  // 6
  {0b111, 0b001, 0b001, 0b001, 0b001},  // 7
  {0b111, 0b101, 0b111, 0b101, 0b111},  // 8
  {0b111, 0b101, 0b111, 0b001, 0b111},  // 9
};
const byte SMILE[8] = {0x00, 0x66, 0x66, 0x00, 0x42, 0x3C, 0x00, 0x00};

byte rows[8];
int shown[2] = {-1, -1};   // -1 means blank
byte count = 0;

void matrixCommand(byte c) {
  Wire.beginTransmission(MATRIX_ADDR);
  Wire.write(c);
  Wire.endTransmission();
}

// Each HT16K33 row is two bytes: the low byte holds the 8 columns.
void drawRows() {
  Wire.beginTransmission(MATRIX_ADDR);
  Wire.write(0x00);
  for (byte r = 0; r < 8; r++) {
    Wire.write(rows[r]);
    Wire.write((byte)0x00);
  }
  Wire.endTransmission();
}

void drawDigit(byte digit, byte x0) {
  for (byte r = 0; r < 5; r++) {
    byte bits = FONT[digit][r];
    for (byte c = 0; c < 3; c++) {
      if (bits & (1 << (2 - c))) rows[r + 1] |= (1 << (x0 + c));
    }
  }
}

void render() {
  for (byte r = 0; r < 8; r++) rows[r] = 0;
  if (shown[0] >= 0) drawDigit(shown[0], 0);
  if (shown[1] >= 0) drawDigit(shown[1], 4);
  drawRows();
}

void beep() {
  tone(BEEP_PIN, 2300, 40);
}

void setup() {
  Serial.begin(9600);
  Wire.begin();
  matrixCommand(0x21);    // oscillator on
  matrixCommand(0x81);    // display on, no blink
  matrixCommand(0xE6);    // brightness
  Serial.println("Matrix ready at 0x70");
  render();
}

void loop() {
  char k = pad.getKey();
  if (!k) return;
  beep();
  if (k >= '0' && k <= '9') {
    shown[0] = shown[1];
    shown[1] = k - '0';
    count++;
  } else if (k == '*') {
    shown[0] = shown[1] = -1;
    count = 0;
  } else if (k == '#') {
    for (byte r = 0; r < 8; r++) rows[r] = SMILE[r];
    drawRows();
    return;
  }
  render();
}
