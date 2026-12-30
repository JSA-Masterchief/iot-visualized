// Run the 130 DC motor module from its two inputs. The wiki's logic: INA high and INB low runs clockwise.
// Here INA gets a PWM signal for speed, and INB is held LOW.
const int INA_PIN = 5;
const int INB_PIN = 6;

void setup() {
  pinMode(INA_PIN, OUTPUT);
  pinMode(INB_PIN, OUTPUT);
  digitalWrite(INB_PIN, LOW);
}

void loop() {
  analogWrite(INA_PIN, 128);
  delay(3000);
  analogWrite(INA_PIN, 255);
  delay(3000);
  analogWrite(INA_PIN, 0);
  delay(1000);
}
