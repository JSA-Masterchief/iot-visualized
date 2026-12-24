// 74HC123 one-shot 1: a rising edge on 1B (pin 2) starts a pulse on 1Q (pin 13). 1A (pin 1) is tied LOW.
// Wiring: 1B (2) <- D2, 1Q (13) -> D3 (read), 1A (1) -> GND, 1R (3) -> 5V,
//         1Cx (14) and 1Rx/Cx (15): a capacitor between 14 and 15, and a resistor from 15 to 5V (set the pulse length),
//         2A (9) -> 5V, 2B (10) -> GND, 2R (11) -> 5V, 2Cx (6) and 2Rx/Cx (7) left open or as its own R-C,
//         VCC (16) -> 5V, GND (8) -> GND.
// The sketch triggers the pulse with a LOW-then-HIGH on pin 2 and reads 1Q.

const int TRIG = 2;
const int OUT = 3;

void setup() {
  pinMode(TRIG, OUTPUT);
  pinMode(OUT, INPUT);
  digitalWrite(TRIG, LOW);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(TRIG, LOW);
  delay(2);
  digitalWrite(TRIG, HIGH);             // rising edge on 1B starts the pulse
  unsigned long start = millis();
  while (digitalRead(OUT) == LOW && millis() - start < 200) { }
  while (digitalRead(OUT) == HIGH) { }
  Serial.print("pulse ms: ");
  Serial.println(millis() - start);
  delay(1000);
}
