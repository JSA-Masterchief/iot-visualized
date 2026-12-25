// Arduino Mega 2560: four hardware serial ports.
// Serial is the USB port (shows in the Serial Monitor). Serial1, Serial2 and Serial3 are on the headers:
//   Serial1: TX1 = D18, RX1 = D19
//   Serial2: TX2 = D16, RX2 = D17
//   Serial3: TX3 = D14, RX3 = D15
// Serial0 (D0 and D1) is the USB line, so it is not used here.

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
  Serial.begin(115200);
  Serial1.begin(9600);
  Serial2.begin(9600);
  Serial3.begin(9600);
  Serial.println("Mega 2560 ready");
}

void loop() {
  digitalWrite(LED_BUILTIN, HIGH);
  Serial1.println("hello from Serial1");
  Serial2.println("hello from Serial2");
  Serial3.println("hello from Serial3");
  Serial.println("sent to Serial1, Serial2 and Serial3");
  delay(500);
  digitalWrite(LED_BUILTIN, LOW);
  delay(500);
}
