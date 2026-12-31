// Read ambient and object temperature from the SEN-IR-TEMP (MLX90614) with the Adafruit MLX90614 library.
#include <Wire.h>
#include <Adafruit_MLX90614.h>

Adafruit_MLX90614 mlx = Adafruit_MLX90614();

void setup() {
  Serial.begin(9600);
  if (!mlx.begin()) {
    Serial.println("MLX90614 not found");
    while (true) {
    }
  }
}

void loop() {
  Serial.print("Ambient = ");
  Serial.print(mlx.readAmbientTempC());
  Serial.print(" C, object = ");
  Serial.print(mlx.readObjectTempC());
  Serial.println(" C");
  delay(500);
}
