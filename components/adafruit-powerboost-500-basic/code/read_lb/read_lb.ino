// Read the low-battery output (LB) of a PowerBoost 500 Basic.
// Wiring: LB -> D2, GND -> GND. LB is pulled up to the battery voltage on the board, so no pull-up is needed here.
// The guide says LB drops low when the battery falls under 3.2 V.

const int LB_PIN = 2;

void setup() {
  pinMode(LB_PIN, INPUT);
  Serial.begin(9600);
}

void loop() {
  if (digitalRead(LB_PIN) == HIGH) {
    Serial.println("battery OK (LB high)");
  } else {
    Serial.println("battery low (LB low): charge it soon");
  }
  delay(1000);
}
