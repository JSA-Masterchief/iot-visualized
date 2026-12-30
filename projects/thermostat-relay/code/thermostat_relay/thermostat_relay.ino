// Thermostat: TMP36 reads the room, the pot sets the target, and a relay switches the heater (an LED here).
// Wiring: TMP36 VS -> 5V, VOUT -> A0, GND -> GND_1
//         setpoint pot CCW -> GND_2, wiper -> A1, CW -> 5V
//         relay VCC -> 5V, GND -> GND_3, D -> D7; COM -> 5V; NO -> 220 Ohm -> heater LED anode
//         heater LED cathode -> GND_1
// Assumes HIGH on D7 turns the relay on (not stated by the module's wiki).

const int TEMP_PIN = A0;
const int SETPOINT_PIN = A1;
const int RELAY_PIN = 7;
const float HYSTERESIS = 0.5;     // degrees either side of the target
bool heating = false;

void setup() {
  pinMode(RELAY_PIN, OUTPUT);
  digitalWrite(RELAY_PIN, LOW);
  Serial.begin(9600);
}

void loop() {
  float volts = analogRead(TEMP_PIN) * 5.0 / 1023.0;
  float celsius = (volts - 0.5) * 100.0;                       // TMP36: 500 mV at 0 C, 10 mV per degree
  float target = 15.0 + analogRead(SETPOINT_PIN) * 15.0 / 1023.0;   // 15 to 30 C

  if (celsius < target - HYSTERESIS) heating = true;
  else if (celsius > target + HYSTERESIS) heating = false;
  digitalWrite(RELAY_PIN, heating ? HIGH : LOW);

  Serial.print("room ");
  Serial.print(celsius, 1);
  Serial.print(" C, target ");
  Serial.print(target, 1);
  Serial.println(heating ? " C, heating" : " C, off");
  delay(1000);
}
