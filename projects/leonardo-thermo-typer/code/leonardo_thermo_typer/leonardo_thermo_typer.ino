// Type the room temperature: the TMP36 on A0, the button on D2. Each press types the reading
// into the focused window, e.g. "23.5 C". The Serial Monitor shows a reading every two seconds.
#include <Keyboard.h>

const byte TEMP_PIN = A0;
const byte BTN = 2;

float readCelsius() {
  long sum = 0;
  for (byte i = 0; i < 8; i++) {
    sum += analogRead(TEMP_PIN);
    delay(2);
  }
  float volts = (sum / 8.0) * 5.0 / 1023.0;   // the Leonardo's ADC reference is 5 V
  return (volts - 0.5) * 100.0;                // TMP36: 0.5 V at 0 C, 10 mV per degree
}

int lastBtn = HIGH;
unsigned long lastPrint = 0;

void setup() {
  pinMode(BTN, INPUT_PULLUP);
  Serial.begin(9600);
  Keyboard.begin();
}

void loop() {
  if (millis() - lastPrint >= 2000) {
    Serial.print("Room: ");
    Serial.println(readCelsius(), 1);
    lastPrint = millis();
  }

  int b = digitalRead(BTN);
  if (lastBtn == HIGH && b == LOW) {
    Keyboard.print(readCelsius(), 1);
    Keyboard.print(" C");
    delay(300);
  }
  lastBtn = b;
}
