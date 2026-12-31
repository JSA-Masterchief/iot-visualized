// Touch piano on an ESP32 DevKitC.
// Touch pads on GPIO13 (T4), GPIO14 (T6), GPIO27 (T7), GPIO33 (T8), GPIO32 (T9).
// Passive buzzer on GPIO25. LED on GPIO26.

const int PADS[5] = {13, 14, 27, 33, 32};
const int NOTES[5] = {523, 587, 659, 784, 880};     // C5 D5 E5 G5 A5
const int BUZZ_PIN = 25;
const int LED_PIN = 26;
const float TOUCH_FRACTION = 0.6;    // touched when below this share of the resting value

int resting[5];

void setup() {
  Serial.begin(115200);
  pinMode(LED_PIN, OUTPUT);
  ledcAttach(BUZZ_PIN, 523, 8);
  ledcWriteTone(BUZZ_PIN, 0);

  delay(2000);                        // keep hands off while the pads calibrate
  for (int i = 0; i < 5; i++) {
    long sum = 0;
    for (int k = 0; k < 20; k++) sum += touchRead(PADS[i]);
    resting[i] = sum / 20;
    Serial.print("pad ");
    Serial.print(i);
    Serial.print(" resting ");
    Serial.println(resting[i]);
  }
}

void loop() {
  int playing = -1;
  for (int i = 0; i < 5; i++) {
    int v = touchRead(PADS[i]);
    if (v < resting[i] * TOUCH_FRACTION) {
      playing = i;
      break;
    }
  }

  if (playing >= 0) {
    ledcWriteTone(BUZZ_PIN, NOTES[playing]);
    digitalWrite(LED_PIN, HIGH);
    Serial.printf("key %d\n", playing);
  } else {
    ledcWriteTone(BUZZ_PIN, 0);
    digitalWrite(LED_PIN, LOW);
  }
  delay(40);
}
