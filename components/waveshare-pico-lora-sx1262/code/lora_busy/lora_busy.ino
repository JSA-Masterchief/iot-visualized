// Reset the SX1262 on the Pico-LoRa-SX1262 (RESET on GP15, low active) and print the BUSY line (GP2). Library-free.
const int PIN_RESET = 15;
const int PIN_BUSY = 2;
const int PIN_CS = 3;

void setup() {
  Serial.begin(115200);
  pinMode(PIN_RESET, OUTPUT);
  pinMode(PIN_BUSY, INPUT);
  pinMode(PIN_CS, OUTPUT);
  digitalWrite(PIN_CS, HIGH);
  digitalWrite(PIN_RESET, LOW);
  delay(20);
  digitalWrite(PIN_RESET, HIGH);
  delay(100);
}

void loop() {
  Serial.print("BUSY = ");
  Serial.println(digitalRead(PIN_BUSY));
  delay(1000);
}
