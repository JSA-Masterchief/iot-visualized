// BCD counter: a button counts 0-9 on four Uno pins; a CD4511B shows the digit on a common-cathode 7-segment LED.
// Wiring: CD4511B A -> D2, B -> D3, C -> D4, D -> D5, LT and BL -> 5V, LE -> GND_1, VDD -> 5V, VSS -> GND_2
//         segments a..g -> 5161AS A..G through 220 Ohm each; 5161AS COM_3 and COM_8 -> GND
//         button leg 1a -> D6, diagonal leg 2b -> GND_1
// Libraries: none

const int BCD_PINS[4] = {2, 3, 4, 5};  // bit 0 (A) to bit 3 (D)
const int BUTTON_PIN = 6;
int count = 0;

void showDigit(int n) {
  for (int bit = 0; bit < 4; bit++) {
    digitalWrite(BCD_PINS[bit], (n >> bit) & 1);
  }
}

void setup() {
  Serial.begin(9600);
  for (int bit = 0; bit < 4; bit++) {
    pinMode(BCD_PINS[bit], OUTPUT);
  }
  pinMode(BUTTON_PIN, INPUT_PULLUP);    // pressed reads LOW
  showDigit(count);
}

void loop() {
  if (digitalRead(BUTTON_PIN) == LOW) {
    delay(30);                          // debounce
    count = (count + 1) % 10;           // 9 rolls back to 0
    showDigit(count);
    Serial.println(count);
    while (digitalRead(BUTTON_PIN) == LOW) {}   // wait for release
    delay(30);
  }
}
