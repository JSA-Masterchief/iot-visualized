// TLC2543 12-bit read. Wiring: CS (15) on D10, DATA INPUT (17) on D11, DATA OUT (16) on D12, I/O CLOCK (18) on D13.
// One 12-clock transfer: the 4-bit channel address goes in on the first 4 clocks, and the previous result comes out.
const int CS_PIN = 10;
const int DIN_PIN = 11;
const int DOUT_PIN = 12;
const int CLK_PIN = 13;
const float VREF = 5.0;                         // REF+ = 5 V, REF- = GND

unsigned int transfer(uint8_t channel) {        // channel 0 to 10
  unsigned int result = 0;
  digitalWrite(CS_PIN, LOW);
  for (int i = 0; i < 12; i++) {
    if (i < 4) {
      digitalWrite(DIN_PIN, (channel >> (3 - i)) & 1);   // 4-bit address, MSB first
    }
    digitalWrite(CLK_PIN, HIGH);
    result = (result << 1) | digitalRead(DOUT_PIN);     // DATA OUT is stable while the clock is high
    digitalWrite(CLK_PIN, LOW);                          // the next bit appears on this falling edge
  }
  digitalWrite(CS_PIN, HIGH);
  return result;
}

void setup() {
  Serial.begin(9600);
  pinMode(CS_PIN, OUTPUT);
  pinMode(DIN_PIN, OUTPUT);
  pinMode(DOUT_PIN, INPUT);
  pinMode(CLK_PIN, OUTPUT);
  digitalWrite(CS_PIN, HIGH);
  digitalWrite(CLK_PIN, LOW);
}

void loop() {
  unsigned int code = transfer(0);               // the result shown is from the previous transfer
  Serial.print("AIN0 code ");
  Serial.print(code);
  Serial.print("  volts ");
  Serial.println(code * VREF / 4096.0, 3);
  delay(300);
}
