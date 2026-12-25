// ADC0832 channel 0, bit-banged. Wiring: CS (pin 1) on D10, DI (pin 5) on D11, DO (pin 6) on D12, CLK (pin 7) on D13.
// Sequence from the datasheet text: start bit, SGL/DIF = 1 (single-ended), ODD/SIGN = 0 (channel 0),
// one settling clock (DO shows a leading zero), then 8 data bits on DO, MSB first.
const int CS_PIN = 10;
const int DI_PIN = 11;
const int DO_PIN = 12;
const int CLK_PIN = 13;

void pulseClock() {
  digitalWrite(CLK_PIN, HIGH);
  delayMicroseconds(5);
  digitalWrite(CLK_PIN, LOW);
  delayMicroseconds(5);
}

int readChannel0() {
  digitalWrite(CS_PIN, LOW);
  int mux[3] = {1, 1, 0};                      // start bit, SGL/DIF, ODD/SIGN
  for (int i = 0; i < 3; i++) {
    digitalWrite(DI_PIN, mux[i]);
    pulseClock();
  }
  pulseClock();                                // settling clock
  int value = 0;
  for (int i = 0; i < 8; i++) {
    digitalWrite(CLK_PIN, HIGH);
    value = (value << 1) | digitalRead(DO_PIN);
    digitalWrite(CLK_PIN, LOW);
  }
  digitalWrite(CS_PIN, HIGH);
  return value;
}

void setup() {
  Serial.begin(9600);
  pinMode(CS_PIN, OUTPUT);
  pinMode(DI_PIN, OUTPUT);
  pinMode(DO_PIN, INPUT);
  pinMode(CLK_PIN, OUTPUT);
  digitalWrite(CS_PIN, HIGH);
  digitalWrite(CLK_PIN, LOW);
}

void loop() {
  int code = readChannel0();
  Serial.print("CH0 code ");
  Serial.print(code);
  Serial.print("  volts ");
  Serial.println(code * 5.0 / 256.0, 3);
  delay(300);
}
