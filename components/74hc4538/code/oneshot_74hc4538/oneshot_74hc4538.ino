// 74HC4538 one-shot 1 used leading-edge retriggerable: a rising edge on A1 (pin 4) starts a pulse on Q1 (pin 6).
// Wiring: 1R (3) and 1B (5) -> 5V, 1A (4) <- D2 (trigger), 1Q (6) -> D3 (read), 1Q-bar (7) open,
//         1Cx (1) and 1Rx/Cx (2): a capacitor between 1 and 2, and a resistor from 2 to 5V (sets the pulse length),
//         2A (12) -> GND, 2B (11) -> 5V, 2R (13) -> 5V, VCC (16) -> 5V, GND (8) -> GND.
// The sketch makes a LOW-then-HIGH on D2 and times the HIGH pulse on D3.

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
  delay(5);
  digitalWrite(TRIG, HIGH);              // rising edge on 1A starts the pulse
  unsigned long start = millis();
  while (digitalRead(OUT) == LOW && millis() - start < 200) { }
  while (digitalRead(OUT) == HIGH) { }
  Serial.print("pulse ms: ");
  Serial.println(millis() - start);
  delay(1000);
}
