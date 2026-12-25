// CD74AC257 / CD74ACT257: quad 2-to-1 mux with OE, channel 1 used
// Select S (pin 1) on D2. Channel 1 input 0 (pin 2) on D3, input 1 (pin 3) on D4, output 1Y (pin 4) read on D5.
// OE (pin 15) is active LOW and tied LOW here, so the outputs are enabled.
// Channels 2 to 4 have their inputs tied LOW.
const int S_PIN = 2;
const int I0_PIN = 3;
const int I1_PIN = 4;
const int Y_PIN = 5;

void setup() {
  pinMode(S_PIN, OUTPUT);
  pinMode(I0_PIN, OUTPUT);
  pinMode(I1_PIN, OUTPUT);
  pinMode(Y_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int sel = 0; sel < 2; sel++) {
    for (int i0 = 0; i0 < 2; i0++) {
      for (int i1 = 0; i1 < 2; i1++) {
        digitalWrite(S_PIN, sel);
        digitalWrite(I0_PIN, i0);
        digitalWrite(I1_PIN, i1);
        delay(5);
        int expected = sel ? i1 : i0;
        int y = digitalRead(Y_PIN);
        Serial.print("S=");
        Serial.print(sel);
        Serial.print(" 1I0=");
        Serial.print(i0);
        Serial.print(" 1I1=");
        Serial.print(i1);
        Serial.print("  1Y=");
        Serial.print(y);
        Serial.println(y == expected ? "  ok" : "  MISMATCH");
      }
    }
  }
  Serial.println("---");
  delay(3000);
}
