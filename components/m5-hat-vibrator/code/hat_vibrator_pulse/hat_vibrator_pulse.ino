// Hat Vibrator: pulses the ERM motor from the MOTOR pin.
// Hat on an M5StickC (ESP32). The pins below are the Hat-Bus names from the docs; the GPIO numbers are set by the
// defines, so check them against the M5StickC pin table on the docs before you wire anything.
#define MOTOR_PIN 26   // set to the StickC pin wired to MOTOR

void setup() {
  pinMode(MOTOR_PIN, OUTPUT);
}

void loop() {
  digitalWrite(MOTOR_PIN, HIGH);   // vibrate
  delay(500);
  digitalWrite(MOTOR_PIN, LOW);    // stop
  delay(1000);
}
