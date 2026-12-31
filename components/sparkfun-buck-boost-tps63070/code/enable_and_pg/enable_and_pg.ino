// SparkFun Buck-Boost (TPS63070): turn the output on and off with EN and watch PG, no library.
// Wiring: EN -> D3, PG -> D2, GND -> GND. Power the board's VIN from 3 V to 16 V first.
// EN is pulled up to VIN by a 10 kOhm resistor on the board (guide), so this sketch never drives it high:
// it pulls it low to switch the output off, and lets go of it to switch the output on.
// PG is an open-drain output (guide), so it needs a pull-up: the Uno's internal one is used here.

const int EN = 3;
const int PG = 2;

void setup() {
  Serial.begin(9600);
  pinMode(PG, INPUT_PULLUP);
}

void loop() {
  pinMode(EN, OUTPUT);
  digitalWrite(EN, LOW);          // output off
  delay(2000);
  pinMode(EN, INPUT);             // let the board's pull-up enable the output
  delay(500);
  Serial.print("power good: ");
  Serial.println(digitalRead(PG) ? "yes" : "no");
  delay(2000);
}
