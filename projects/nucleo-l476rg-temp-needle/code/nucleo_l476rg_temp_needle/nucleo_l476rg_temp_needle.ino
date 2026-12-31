// Temperature needle on the Nucleo-64 L476RG.
// A DHT22 on D2 reads the air temperature. The SG90 servo on D9 turns a
// needle across a dial: TEMP_LOW C at the left stop, TEMP_HIGH C at the right.
#include <DHT.h>
#include <Servo.h>

const int DHT_PIN = 2;
const int SERVO_PIN = 9;
const float TEMP_LOW = 15.0;
const float TEMP_HIGH = 35.0;

DHT dht(DHT_PIN, DHT22);
Servo needle;

void setup() {
  Serial.begin(115200);
  dht.begin();
  needle.attach(SERVO_PIN);
  needle.write(0);
}

void loop() {
  float tempC = dht.readTemperature();
  if (isnan(tempC)) {
    Serial.println("sensor read failed");
    delay(2000);
    return;
  }

  float clamped = constrain(tempC, TEMP_LOW, TEMP_HIGH);
  int angle = (int)((clamped - TEMP_LOW) * 180.0 / (TEMP_HIGH - TEMP_LOW));
  needle.write(angle);

  Serial.print("temp C ");
  Serial.print(tempC, 1);
  Serial.print("  needle ");
  Serial.println(angle);

  delay(2000);                          // the DHT22 needs about 2 s between reads
}
