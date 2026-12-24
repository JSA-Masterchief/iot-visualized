// Arduino Leonardo: blink the L LED (LED_BUILTIN, pin 13) and print a counter on the USB serial port.

unsigned long count = 0;

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
  Serial.begin(9600);
}

void loop() {
  digitalWrite(LED_BUILTIN, HIGH);
  delay(250);
  digitalWrite(LED_BUILTIN, LOW);
  delay(250);
  Serial.println(++count);
}
