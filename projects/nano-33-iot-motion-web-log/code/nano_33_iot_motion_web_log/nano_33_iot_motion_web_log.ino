// Motion log web page on the Arduino Nano 33 IoT.
// A PIR sensor on D2 counts movements. The pot on A0 sets how long the LED
// on D4 stays lit (5 to 60 s). The buzzer on D5 chirps on each movement.
// The clear button on D6 resets the count. The web page shows the count and
// the time since the last movement, and refreshes every five seconds.
#include <SPI.h>
#include <WiFiNINA.h>

char ssid[] = "YOUR_WIFI_NAME";
char pass[] = "YOUR_WIFI_PASSWORD";

const int PIR_PIN = 2;
const int POT_PIN = A0;
const int LAMP_PIN = 4;
const int BUZZER_PIN = 5;
const int CLEAR_BUTTON = 6;

WiFiServer server(80);
volatile bool motionSeen = false;
unsigned long count = 0;
unsigned long lastMotion = 0;
unsigned long lampUntil = 0;
bool lastClear = HIGH;

void onMotion() {
  motionSeen = true;                 // keep the interrupt short
}

unsigned long holdMs() {
  return 5000UL + (unsigned long)analogRead(POT_PIN) * 55000UL / 1023UL;
}

void sendPage(WiFiClient &client) {
  unsigned long sinceS = lastMotion ? (millis() - lastMotion) / 1000 : 0;
  client.println("HTTP/1.1 200 OK");
  client.println("Content-Type: text/html");
  client.println("Connection: close");
  client.println();
  client.println("<!DOCTYPE html><html><head><meta http-equiv='refresh' content='5'></head>");
  client.println("<body style='font-family:sans-serif'><h2>Motion log</h2>");
  client.print("<p>Movements counted: "); client.print(count); client.println("</p>");
  if (lastMotion) {
    client.print("<p>Last movement "); client.print(sinceS); client.println(" s ago</p>");
  } else {
    client.println("<p>No movement yet</p>");
  }
  client.print("<p>LED hold: "); client.print(holdMs() / 1000); client.println(" s</p>");
  client.println("</body></html>");
}

void setup() {
  Serial.begin(115200);
  pinMode(PIR_PIN, INPUT);
  pinMode(LAMP_PIN, OUTPUT);
  pinMode(BUZZER_PIN, OUTPUT);
  pinMode(CLEAR_BUTTON, INPUT_PULLUP);
  attachInterrupt(digitalPinToInterrupt(PIR_PIN), onMotion, RISING);

  while (WiFi.begin(ssid, pass) != WL_CONNECTED) {
    Serial.println("joining Wi-Fi...");
    delay(3000);
  }
  Serial.print("open http://");
  Serial.println(WiFi.localIP());
  server.begin();
}

void loop() {
  if (motionSeen) {
    motionSeen = false;
    count++;
    lastMotion = millis();
    lampUntil = millis() + holdMs();
    tone(BUZZER_PIN, 2200, 80);
    Serial.print("motion, count ");
    Serial.println(count);
  }

  digitalWrite(LAMP_PIN, millis() < lampUntil ? HIGH : LOW);

  bool clear = digitalRead(CLEAR_BUTTON);
  if (clear == LOW && lastClear == HIGH) {
    count = 0;
    lastMotion = 0;
    delay(30);
  }
  lastClear = clear;

  WiFiClient client = server.available();
  if (client) {
    while (client.connected() && client.available()) {
      if (client.read() == '\n') break;
    }
    sendPage(client);
    delay(1);
    client.stop();
  }
}
