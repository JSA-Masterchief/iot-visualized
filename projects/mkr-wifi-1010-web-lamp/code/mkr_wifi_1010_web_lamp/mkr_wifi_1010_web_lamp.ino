// Web-controlled lamp on the Arduino MKR WiFi 1010.
// A tiny web server on the home network turns the LED on D5 on and off.
// The pot on A0 sets the brightness, and the button on D4 toggles the lamp.
#include <SPI.h>
#include <WiFiNINA.h>

char ssid[] = "YOUR_WIFI_NAME";
char pass[] = "YOUR_WIFI_PASSWORD";

const int LAMP_PIN = 5;
const int BUTTON_PIN = 4;
const int POT_PIN = A0;

WiFiServer server(80);
bool lampOn = false;
bool lastButton = HIGH;

void setLamp(bool on) {
  lampOn = on;
  if (!lampOn) {
    analogWrite(LAMP_PIN, 0);
  }
}

int brightness() {
  return map(analogRead(POT_PIN), 0, 1023, 0, 255);
}

void sendPage(WiFiClient &client) {
  client.println("HTTP/1.1 200 OK");
  client.println("Content-Type: text/html");
  client.println("Connection: close");
  client.println();
  client.println("<!DOCTYPE html><html><body style='font-family:sans-serif'>");
  client.print("<h2>Lamp is ");
  client.print(lampOn ? "ON" : "OFF");
  client.println("</h2>");
  client.print("<p>Brightness from the pot: ");
  client.print(brightness());
  client.println(" of 255</p>");
  client.println("<p><a href='/on'>ON</a> &nbsp; <a href='/off'>OFF</a></p>");
  client.println("</body></html>");
}

void setup() {
  Serial.begin(115200);
  pinMode(LAMP_PIN, OUTPUT);
  pinMode(BUTTON_PIN, INPUT_PULLUP);

  while (WiFi.begin(ssid, pass) != WL_CONNECTED) {
    Serial.println("joining Wi-Fi...");
    delay(3000);
  }
  Serial.print("open http://");
  Serial.println(WiFi.localIP());
  server.begin();
}

void loop() {
  bool button = digitalRead(BUTTON_PIN);
  if (button == LOW && lastButton == HIGH) {
    setLamp(!lampOn);
    delay(30);
  }
  lastButton = button;

  if (lampOn) {
    analogWrite(LAMP_PIN, brightness());
  }

  WiFiClient client = server.available();
  if (client) {
    String line = "";
    while (client.connected() && client.available()) {
      char c = client.read();
      if (c == '\n') break;
      line += c;
    }
    if (line.indexOf("GET /on") >= 0) setLamp(true);
    if (line.indexOf("GET /off") >= 0) setLamp(false);
    sendPage(client);
    delay(1);
    client.stop();
  }
}
