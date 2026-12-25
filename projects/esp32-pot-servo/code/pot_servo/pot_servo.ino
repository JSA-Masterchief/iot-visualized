// A potentiometer on ADC1 (GPIO34) steers an SG90 servo on GPIO26.
// Wiring: pot CW end to 3V3, CCW end to GND, wiper to GPIO34.
//         servo red to 5V, brown to GND, orange to GPIO26.
// The servo signal is a 50 Hz PWM from the ESP32's LEDC hardware (core 3.x API).

const int POT_PIN = 34;      // ADC1_CH6, input only
const int SERVO_PIN = 26;    // PWM output
const int SERVO_HZ = 50;     // one pulse every 20 ms
const int PWM_BITS = 16;
const uint32_t PERIOD_US = 20000;

// Convert a pulse width in microseconds to a 16-bit duty value.
uint32_t pulseToDuty(uint32_t us) {
  return (uint32_t)((uint64_t)us * ((1UL << PWM_BITS) - 1) / PERIOD_US);
}

void setup() {
  Serial.begin(115200);
  analogReadResolution(12);                     // 0..4095
  ledcAttach(SERVO_PIN, SERVO_HZ, PWM_BITS);
}

void loop() {
  int raw = analogRead(POT_PIN);                // 0..4095
  int angle = map(raw, 0, 4095, 0, 180);        // 0..180 degrees
  uint32_t us = map(angle, 0, 180, 500, 2400);  // SG90 pulse width
  ledcWrite(SERVO_PIN, pulseToDuty(us));

  Serial.printf("pot %4d  angle %3d  pulse %4lu us\n", raw, angle, (unsigned long)us);
  delay(20);
}
