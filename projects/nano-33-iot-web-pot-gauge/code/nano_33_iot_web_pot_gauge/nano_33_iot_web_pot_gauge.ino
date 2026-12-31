// Pot gauge web page for the Arduino Nano 33 IoT.
// The pot on A0 is shown as a bar and a percentage on a web page.
// The LED on D2 lights above 75 %.
#include <SPI.h>
#include <WiFiNINA.h>

char ssid[] = "YOUR_WIFI_NAME";
char pass[] = "YOUR_WIFI_PASSWORD";

const int POT_PIN = A0;
const int LAMP_PIN = 2;
const int THRESHOLD = 75;

WiFiServer server(80);

int percentOfPot() {
  long raw = analogRead(POT_PIN);     // 0..1023 with the default 10-bit ADC
  return (raw * 100) / 1023;
}

void sendPage(WiFiClient &client, int pct) {
  client.println("HTTP/1.1 200 OK");
  client.println("Content-Type: text/html");
  client.println("Connection: close");
  client.println();
  client.println("<!DOCTYPE html><html><head>");
  client.println("<meta http-equiv='refresh' content='1'></head>");
  client.println("<body style='font-family:sans-serif'><h2>Pot reading</h2>");
  client.print("<div style='width:300px;border:1px solid #333'>");
  client.print("<div style='height:24px;background:#2a7;width:");
  client.print(pct);
  client.println("%'></div></div>");
  client.print("<p>");
  client.print(pct);
  client.println(" %</p></body></html>");
}

void setup() {
  Serial.begin(115200);
  pinMode(LAMP_PIN, OUTPUT);

  while (WiFi.begin(ssid, pass) != WL_CONNECTED) {
    Serial.println("joining Wi-Fi...");
    delay(3000);
  }
  Serial.print("open http://");
  Serial.println(WiFi.localIP());
  server.begin();
}

void loop() {
  int pct = percentOfPot();
  digitalWrite(LAMP_PIN, pct > THRESHOLD ? HIGH : LOW);

  WiFiClient client = server.available();
  if (client) {
    while (client.connected() && client.available()) {
      if (client.read() == '\n') break;     // discard the request line
    }
    sendPage(client, pct);
    delay(1);
    client.stop();
  }
}
