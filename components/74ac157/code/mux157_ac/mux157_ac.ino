// CD74AC157 / CD74ACT157: quad 2-to-1 mux, channel 1 used
// Select A/B (pin 1) on D2. Channel 1 data A (pin 2) on D3, data B (pin 3) on D4, output 1Y (pin 4) read on D5.
// Strobe G (pin 15) is active LOW and tied LOW here, so the output is enabled.
// Channels 2 to 4 have their data inputs tied LOW.
const int S_PIN = 2;
const int A_PIN = 3;
const int B_PIN = 4;
const int Y_PIN = 5;

void setup() {
  pinMode(S_PIN, OUTPUT);
  pinMode(A_PIN, OUTPUT);
  pinMode(B_PIN, OUTPUT);
  pinMode(Y_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  for (int sel = 0; sel < 2; sel++) {
    for (int a = 0; a < 2; a++) {
      for (int b = 0; b < 2; b++) {
        digitalWrite(S_PIN, sel);
        digitalWrite(A_PIN, a);
        digitalWrite(B_PIN, b);
        delay(5);
        int expected = sel ? b : a;
        int y = digitalRead(Y_PIN);
        Serial.print("S=");
        Serial.print(sel);
        Serial.print(" A=");
        Serial.print(a);
        Serial.print(" B=");
        Serial.print(b);
        Serial.print("  1Y=");
        Serial.print(y);
        Serial.println(y == expected ? "  ok" : "  MISMATCH");
      }
    }
  }
  Serial.println("---");
  delay(3000);
}
