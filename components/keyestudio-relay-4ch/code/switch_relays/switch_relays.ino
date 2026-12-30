// Switch relay channels 1 and 2 on D2 and D3. The wiki says these modules are active HIGH:
// HIGH energises the relay coil, LOW releases it. The sketch alternates the two channels.
const int CH1 = 2;
const int CH2 = 3;

void setup() {
  pinMode(CH1, OUTPUT);
  pinMode(CH2, OUTPUT);
  digitalWrite(CH1, LOW);
  digitalWrite(CH2, LOW);
}

void loop() {
  digitalWrite(CH1, HIGH);
  delay(1000);
  digitalWrite(CH1, LOW);
  digitalWrite(CH2, HIGH);
  delay(1000);
  digitalWrite(CH2, LOW);
}
