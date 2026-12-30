// Read the ANO navigation encoder: five buttons and a two-pin rotary encoder.
// COMA and COMB are wired to GND, so every pin reads LOW when pressed or closed.
// Wiring: ENCA -> D2, ENCB -> D3, SW1 -> D4, SW2 -> D5, SW3 -> D6, SW4 -> D7, SW5 -> D8, COMA -> GND, COMB -> GND.

const byte ENC_A = 2, ENC_B = 3;
const byte BUTTONS[5] = {4, 5, 6, 7, 8};            // SW1..SW5: centre, down, right, up, left
const char *NAMES[5] = {"centre", "down", "right", "up", "left"};
int lastA = HIGH;
long position = 0;

void setup() {
  Serial.begin(9600);
  pinMode(ENC_A, INPUT_PULLUP);
  pinMode(ENC_B, INPUT_PULLUP);
  for (byte i = 0; i < 5; i++) pinMode(BUTTONS[i], INPUT_PULLUP);
  lastA = digitalRead(ENC_A);
}

void loop() {
  int a = digitalRead(ENC_A);
  if (a != lastA && a == LOW) {                     // one step on the falling edge of A
    position += (digitalRead(ENC_B) == HIGH) ? 1 : -1;
    Serial.print("wheel position ");
    Serial.println(position);
  }
  lastA = a;
  for (byte i = 0; i < 5; i++) {
    if (digitalRead(BUTTONS[i]) == LOW) {
      Serial.print("button ");
      Serial.println(NAMES[i]);
      delay(150);                                   // crude debounce
    }
  }
}
