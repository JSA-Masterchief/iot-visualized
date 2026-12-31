// Read the 8421 BCD rotary switch: bits 8, 4, 2, 1 on D5, D4, D3, D2. The common pin is tied to 5V (wiki pin 5).
// The contacts are active high, so the code is the four bits read as one number (0 to 15).
const int BIT_PINS[4] = {5, 4, 3, 2};   // bit 8, bit 4, bit 2, bit 1

void setup() {
  for (int i = 0; i < 4; i++) {
    pinMode(BIT_PINS[i], INPUT);
  }
  Serial.begin(9600);
}

void loop() {
  int code = 0;
  for (int i = 0; i < 4; i++) {
    code = (code << 1) | digitalRead(BIT_PINS[i]);
  }
  Serial.print("position ");
  Serial.println(code, HEX);
  delay(200);
}
