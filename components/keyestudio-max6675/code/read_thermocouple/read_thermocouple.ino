// Read a K-type thermocouple through a MAX6675 on the Uno.
// The 16-bit frame is read by bit-banging SCK; bit 2 flags an open thermocouple.
// The wiki gives 0.25 C per count (12-bit resolution), so temperature = count * 0.25.
const int CS_PIN = 10;
const int SO_PIN = 12;
const int SCK_PIN = 13;

void setup() {
  Serial.begin(9600);
  pinMode(CS_PIN, OUTPUT);
  digitalWrite(CS_PIN, HIGH);
  pinMode(SCK_PIN, OUTPUT);
  digitalWrite(SCK_PIN, LOW);
  pinMode(SO_PIN, INPUT);
}

unsigned int readFrame() {
  unsigned int value = 0;
  digitalWrite(CS_PIN, LOW);
  for (int i = 0; i < 16; i++) {
    digitalWrite(SCK_PIN, HIGH);
    delayMicroseconds(2);
    value <<= 1;
    if (digitalRead(SO_PIN) == HIGH) {
      value |= 1;
    }
    digitalWrite(SCK_PIN, LOW);
    delayMicroseconds(2);
  }
  digitalWrite(CS_PIN, HIGH);
  return value;
}

void loop() {
  unsigned int frame = readFrame();
  if (frame & 0x0004) {
    Serial.println("thermocouple open");
  } else {
    float celsius = ((frame >> 3) & 0x0FFF) * 0.25;
    Serial.println(celsius);
  }
  delay(1000);
}
