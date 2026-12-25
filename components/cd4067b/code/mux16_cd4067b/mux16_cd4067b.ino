// CD4067B 16-channel multiplexer. Channels CH0..CH3 driven by the board on D2..D5 (pins 9, 8, 7, 6).
// COMMON (pin 1) read on A0. Address A on D6 (pin 10), B on D7 (pin 11). C and D (pins 14, 13) and INHIBIT (pin 15) tied low.
// Test: address 0..3 selects CH0..CH3 in turn; COMMON should follow the channel's level.

const int CH_PIN[4] = {2, 3, 4, 5};    // CH0..CH3
const int A_PIN = 6;
const int B_PIN = 7;
const int COM_PIN = A0;

void setup() {
  for (int i = 0; i < 4; i++) pinMode(CH_PIN[i], OUTPUT);
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  pinMode(COM_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  int levels[4] = {1, 0, 1, 0};   // what each channel is driven to
  for (int i = 0; i < 4; i++) digitalWrite(CH_PIN[i], levels[i]);

  for (int addr = 0; addr < 4; addr++) {
    digitalWrite(A_PIN, addr & 1);
    digitalWrite(B_PIN, (addr >> 1) & 1);
    delay(5);
    Serial.print("channel ");
    Serial.print(addr);
    Serial.print(" driven ");
    Serial.print(levels[addr]);
    Serial.print("  COMMON reads ");
    Serial.println(digitalRead(COM_PIN));
  }
  delay(2000);
}
