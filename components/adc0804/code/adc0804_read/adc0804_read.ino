// ADC0804 parallel read. CS is tied to GND. DB0..DB7 on D2..D9 (DB0 on D2), WR on D10, RD on D11, INTR on D12.
// The chip needs a clock (external, or an RC network on CLK R). VREF/2 must be 2.5 V for a 0 to 5 V input.
const int DB[8] = {2, 3, 4, 5, 6, 7, 8, 9};
const int WR_PIN = 10;
const int RD_PIN = 11;
const int INTR_PIN = 12;

int readAdc() {
  digitalWrite(WR_PIN, LOW);
  delayMicroseconds(2);
  digitalWrite(WR_PIN, HIGH);                  // rising edge of WR starts the conversion
  unsigned long start = millis();
  while (digitalRead(INTR_PIN) == HIGH) {      // INTR goes low when the conversion is done
    if (millis() - start > 50) return -1;      // give up if there is no clock or wiring problem
  }
  digitalWrite(RD_PIN, LOW);
  delayMicroseconds(2);
  int value = 0;
  for (int i = 7; i >= 0; i--) {
    value |= digitalRead(DB[i]) << i;
  }
  digitalWrite(RD_PIN, HIGH);
  return value;
}

void setup() {
  Serial.begin(9600);
  pinMode(WR_PIN, OUTPUT);
  pinMode(RD_PIN, OUTPUT);
  pinMode(INTR_PIN, INPUT_PULLUP);
  digitalWrite(WR_PIN, HIGH);
  digitalWrite(RD_PIN, HIGH);
  for (int i = 0; i < 8; i++) pinMode(DB[i], INPUT);
}

void loop() {
  int code = readAdc();
  if (code < 0) {
    Serial.println("no conversion: check the clock and INTR");
  } else {
    Serial.print("code ");
    Serial.print(code);
    Serial.print("  volts ");
    Serial.println(code * 5.0 / 256.0, 3);
  }
  delay(300);
}
