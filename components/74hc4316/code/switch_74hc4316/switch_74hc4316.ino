// 74HC4316: toggle switch 1 through its control pin 1S (pin 15) on D2 and read the 1Z side on D3.
// Wiring: 1S (15) <- D2, 1Z (1) -> D3 (add a 10 kOhm pull-up from D3 to 5V), 1Y (2) <- D5 (driven LOW in the sketch),
//         E (7) -> GND (E is active LOW: truth table 16-1),
//         VEE (9) -> GND, VCC (16) -> 5V, GND (8) -> GND, 2S..4S tied to GND.
// With E low, 1S HIGH closes switch 1 (D3 reads LOW through the switch); 1S LOW opens it (D3 pulled HIGH).

const int CTRL = 2;
const int SENSE = 3;
const int COMMON_Y = 5;

void setup() {
  pinMode(CTRL, OUTPUT);
  pinMode(SENSE, INPUT);
  pinMode(COMMON_Y, OUTPUT);
  digitalWrite(COMMON_Y, LOW);
  Serial.begin(9600);
}

void loop() {
  for (int level = 0; level < 2; level++) {
    digitalWrite(CTRL, level);
    delay(20);
    Serial.print("1S = ");
    Serial.print(level);
    Serial.print("  sense pin reads ");
    Serial.println(digitalRead(SENSE));
    delay(1000);
  }
}
