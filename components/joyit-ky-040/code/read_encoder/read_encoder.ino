// Read the KY-040 rotary encoder: CLK on D3, DT on D4, push switch SW on D5.
// On each CLK edge, the level of DT tells the direction (Joy-IT manual, same pins).
const int PIN_CLK = 3;
const int PIN_DT = 4;
const int PIN_SW = 5;
int lastClk;
int counter = 0;

void setup() {
  pinMode(PIN_CLK, INPUT_PULLUP);
  pinMode(PIN_DT, INPUT_PULLUP);
  pinMode(PIN_SW, INPUT_PULLUP);
  lastClk = digitalRead(PIN_CLK);
  Serial.begin(9600);
}

void loop() {
  int clk = digitalRead(PIN_CLK);
  if (clk != lastClk) {
    if (digitalRead(PIN_DT) != clk) {
      counter++;
    } else {
      counter--;
    }
    Serial.println(counter);
  }
  lastClk = clk;
  if (digitalRead(PIN_SW) == LOW) {
    Serial.println("button");
    delay(200);
  }
}
