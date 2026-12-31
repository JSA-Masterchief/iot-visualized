"""Batch: M5Stack radio and cellular Units, round 15, group m5more (file 2 of 3).

Every SKU, Product Size, spec value and PinMap row below was copied from the Unit's page on docs.m5stack.com
(downloaded with curl, read as text). All of these Units use the docs' HY2.0-4P PinMap on PORT C: GND, 5V, UART_RX
(yellow wire), UART_TX (white wire). The unit() builder and the UART sketch come from batch_m5_12.py: importing it also
rewrites that file's ten parts with the same content.
"""
from batch_m5_12 import unit, uno, gnd, v5, uart_echo


def sig_in(label, text):
    return (label, "sig_in", text, {})


def sig_out(label, text):
    return (label, "sig_out", text, dict(drives_v=0))


def uart_pins(rx_text, tx_text):
    return [gnd(), v5(),
            sig_in("UART_RX", rx_text),
            sig_out("UART_TX", tx_text)]


UART_WIRING = uno(sig=(("UART_TX", "D2"), ("UART_RX", "D3")))
RX_NOTE = "UART receive on the Unit (yellow wire, docs: UART_RX). Connect it to the host's TX."
TX_NOTE = "UART transmit from the Unit (white wire, docs: UART_TX). Connect it to the host's RX."
LEVEL_NOTE = "The docs give no logic level for these lines: check the Unit's schematic before you wire a 3.3 V board."

# ------------------------------------------------------------------ 1. UWB
unit(
    cid="m5-unit-uwb", name="M5Stack Unit UWB", slug="Unit_UWB",
    summary="An ultra-wideband ranging Unit: an STM32F103C8T6 controller with a UWB radio on PORT C, with AT commands over UART at 115200 baud.",
    specs=[("SKU", "U100"), ("MCU", "STM32F103C8T6"), ("Data transfer rate", "110 kbit/s, 850 kbit/s, and 6.8 Mbit/s"),
           ("Frequency band", "6 bands: from 3.5 GHz to 6.5 GHz"), ("Transmit power", "-14 dBm/-10 dBm"),
           ("Supported packet size", "1023 bytes"), ("Modulation method", "BPM (Binary Phase Modulation) and BPSK (Binary Phase Shift Keying)"),
           ("FDMA", "6 channels"), ("Serial communication", "baud rate: 115200"), ("Product Size", "48.0 x 24.0 x 8.0mm")],
    size=(48, 24, 8),
    pins=uart_pins(RX_NOTE, TX_NOTE),
    chip=("UWB radio", "The ultra-wideband radio behind the STM32 (the docs list a DW1000 datasheet and a BU01 specification)."),
    chip_size=(8.0, 8.0, 2.0), chip_at=(-10.0, 0.0),
    gotchas=["The docs' firmware note says this Unit's firmware sends ranging information only and does not carry custom data.",
             "The docs give 115200 baud for serial communication: SoftwareSerial may drop bytes at that rate on an Uno.",
             LEVEL_NOTE],
    title="Unit UWB: UART pins at 115200 baud (echo demo)",
    sname="uwb_uart_echo",
    stext=uart_echo("Unit UWB: shows the UART wiring on PORT C at 115200 baud. The AT commands are in the docs.",
                    "The docs' AT command list is the reference; this sketch only forwards bytes.", 115200),
    wiring=UART_WIRING,
    interfaces=("UART",), category="sensor")

# ------------------------------------------------------------------ 2. ZigBee
unit(
    cid="m5-unit-zigbee", name="M5Stack Unit ZigBee", slug="Unit_ZigBee",
    summary="A ZigBee Unit with a CC2630F128 Cortex-M3 radio on PORT C, sending and receiving over UART at 38400 baud (8N1 default).",
    specs=[("SKU", "U110"), ("CC2630F128", "ARM Cortex-M3 32-bit"), ("Communication Method", "UART 38400bps 8N1 (default)"),
           ("Communication Range", "1 km (open area)"), ("Operating Frequency", "2.4 GHz (2405MHz-2480MHz, 5MHz steps)"),
           ("Net Weight", "24g"), ("Product Size", "71.5 x 24 x 8mm")],
    size=(71.5, 24, 8),
    pins=uart_pins(RX_NOTE, TX_NOTE),
    chip=("CC2630F128 radio", "The Cortex-M3 wireless MCU that runs the ZigBee stack (docs: CC2630F128)."),
    chip_size=(8.0, 8.0, 1.5), chip_at=(-22.0, 0.0),
    gotchas=["The docs give 38400 baud, 8N1 as the default. Use the same settings in the host sketch.",
             "The docs' examples are P2P chat and RSSI tests with a coordinator. Read the protocol section before you write your own frames.",
             LEVEL_NOTE],
    title="Unit ZigBee: UART pins at 38400 baud (echo demo)",
    sname="zigbee_uart_echo",
    stext=uart_echo("Unit ZigBee: shows the UART wiring on PORT C at 38400 baud (the docs' default).",
                    "The docs' protocol section lists the frames; this sketch only forwards bytes.", 38400),
    wiring=UART_WIRING,
    interfaces=("UART",), category="wireless")

# ------------------------------------------------------------------ 3. LoRaE220-433
unit(
    cid="m5-unit-lorae220-433", name="M5Stack Unit LoRaE220-433", slug="Unit_LoRaE220-433",
    summary="A 433 MHz LoRa Unit: an E220-400T22S module (LLCC68 chip) with a rubber duck SMA antenna, on PORT C with serial at 115200 baud.",
    specs=[("SKU", "U170-433"), ("LoRa module", "E220-400T22S@LLCC68"), ("Supported frequency", "Default 433MHz (supports 410.125 to 493.125 MHz)"),
           ("Maximum transmit power", "22dBm, software-adjustable in multiple levels"), ("Receive sensitivity", "-129 dBm"),
           ("Supply voltage", "5V"), ("Communication method", "Serial communication (115200)"),
           ("Antenna", "Rubber duck antenna (@2.5dBi, total length 110mm, SMA male)"), ("Product Size", "71.4 x 24.0 x 8.0mm")],
    size=(71.4, 24.0, 8.0),
    pins=uart_pins(RX_NOTE, TX_NOTE),
    chip=("E220-400T22S LoRa module", "The LoRa radio module with an LLCC68 chip (docs: E220-400T22S@LLCC68)."),
    chip_size=(16.0, 16.0, 3.0), chip_at=(-18.0, 0.0),
    gotchas=["The docs say to check your local radio rules and set the band and power before use.",
             "The docs list transmission, WOR transmit, WOR receive and sleep as working modes. The sketch does not change the mode the module is in.",
             LEVEL_NOTE],
    title="Unit LoRaE220-433: UART pins at 115200 baud (echo demo)",
    sname="lorae433_uart_echo",
    stext=uart_echo("Unit LoRaE220-433: shows the UART wiring on PORT C at 115200 baud.",
                    "The module's parameter and send commands are in the docs' Arduino library; this sketch only forwards bytes.", 115200),
    wiring=UART_WIRING,
    interfaces=("UART", "LoRa"), category="wireless")

# ------------------------------------------------------------------ 4. LoRaE220-920
unit(
    cid="m5-unit-lorae220-920", name="M5Stack Unit LoRaE220-920", slug="Unit_LoRaE220-920",
    summary="A 920 MHz LoRa Unit for Japan (Telec): an E220-900T22S module with an LLCC68 chip and an SMA antenna, on PORT C with serial communication.",
    specs=[("SKU", "U170"), ("LoRa module", "E220-900T22S (JP) @ Telec (001-P01730)"), ("Module chip", "LLCC68"),
           ("Supported frequency", "920MHz (920.6 to 928.0 MHz)"), ("Maximum transmit power", "13dBm (approx. 20mW)"),
           ("Communication range", "Up to 5 kilometers"), ("Supply voltage", "5V"), ("Communication method", "Serial communication"),
           ("Product Size", "71.4 x 24.0 x 8.0mm")],
    size=(71.4, 24.0, 8.0),
    pins=uart_pins(RX_NOTE, TX_NOTE),
    chip=("E220-900T22S LoRa module", "The Japan-band LoRa module with an LLCC68 chip (docs: E220-900T22S (JP), Telec 001-P01730)."),
    chip_size=(16.0, 16.0, 3.0), chip_at=(-18.0, 0.0),
    gotchas=["This Unit is for the Japanese band (Telec 001-P01730 in the docs): check the frequency rules where you use it.",
             "The docs say the module's parameters are read and written over UART at 9600 bps, 8N1, and the M0 and M1 pins set the working mode.",
             LEVEL_NOTE],
    title="Unit LoRaE220-920: UART pins at 9600 baud (parameter demo)",
    sname="lorae920_uart_echo",
    stext=uart_echo("Unit LoRaE220-920: shows the UART wiring on PORT C at 9600 baud (the docs' parameter rate).",
                    "The docs' parameter table is the reference; this sketch only forwards bytes.", 9600),
    wiring=UART_WIRING,
    interfaces=("UART", "LoRa"), category="wireless")

# ------------------------------------------------------------------ 5. NB-IoT CN (SIM7020C)
unit(
    cid="m5-unit-nbiot-cn", name="M5Stack Unit NBIoT-CN", slug="Unit_NBIoT-CN",
    summary="A China NB-IoT Unit: a SIM7020C cellular module on PORT C, controlled over UART at 115200 baud with TCP, UDP, CoAP, MQTT and HTTP in its firmware.",
    specs=[("SKU", "U112"), ("Communication module", "SIM7020C"), ("Supported Cat-NB bands", "B1/B3/B5/B8"),
           ("Network protocols", "TCP/UDP/LWM2M/COAP/ MQTT/HTTP/HTTPS/ TLS/DTLS/DNS/NTP/ PING/OneNET/Telecom Cloud/Ayla Cloud*"),
           ("Communication method", "UART 115200bps"), ("Net weight", "12.8g"), ("Product Size", "71.5 x 24 x 8mm")],
    size=(71.5, 24, 8),
    pins=uart_pins(RX_NOTE, TX_NOTE),
    chip=("SIM7020C module", "The NB-IoT cellular module on the Unit (docs: SIM7020C, SIM7020 Series datasheet)."),
    chip_size=(16.0, 16.0, 3.0), chip_at=(-18.0, 0.0),
    gotchas=["The docs list bands B1, B3, B5 and B8 for Cat-NB. A network outside those bands will not register.",
             "The module needs a SIM card and a network. The docs' application notes cover the AT command flow.",
             "115200 baud is too fast for SoftwareSerial on an Uno to be reliable: use a board with a second hardware UART for real traffic."],
    title="Unit NBIoT-CN: UART pins at 115200 baud (echo demo)",
    sname="nbiot_cn_uart_echo",
    stext=uart_echo("Unit NBIoT-CN: shows the UART wiring on PORT C at 115200 baud. AT commands go to the SIM7020C.",
                    "The SIM7020 application notes in the docs list the AT commands; this sketch only forwards bytes.", 115200),
    wiring=UART_WIRING,
    interfaces=("UART", "NB-IoT"), category="wireless")

# ------------------------------------------------------------------ 6. NB-IoT2 (SIM7028)
unit(
    cid="m5-unit-nbiot2", name="M5Stack Unit NBIoT2", slug="Unit_NBIoT2",
    summary="An NB-IoT Unit with a SIM7028 cellular module on PORT C, with a wider list of NB-IoT bands than the CN version and UART at 115200 baud.",
    specs=[("SKU", "U111-B"), ("Communication module", "SIM7028"),
           ("Supported Cat-NB bands", "B1/B2/B3/B4/B5/B8/B12/B13/B14/B17/B18/B19/B20/B25/B26/B28/B66/B70/B85"),
           ("Network protocols", "TCP/UDP/HTTP/TLS*/DTLS*/DNS/NTP/PING/LWM2M/COAP*/MQTT/MQTTS/SSL"),
           ("Communication method", "UART 115200bps"), ("Power consumption test", "Standby current: DC 5V/3.1mA Network current: DC 5V/36mA"),
           ("Product Size", "71.5 x 24 x 8mm"), ("Product weight", "12.4g")],
    size=(71.5, 24, 8),
    pins=uart_pins(RX_NOTE, TX_NOTE),
    chip=("SIM7028 module", "The NB-IoT cellular module on the Unit (docs: SIM7028 datasheet and application notes)."),
    chip_size=(16.0, 16.0, 3.0), chip_at=(-18.0, 0.0),
    gotchas=["The docs list many NB-IoT bands (B1 to B85). Check your operator's band before you buy a SIM plan.",
             "The docs give standby current of 3.1 mA and network current of 36 mA at 5 V: power the Unit from the 5 V pin, not a logic pin.",
             "115200 baud is too fast for SoftwareSerial on an Uno to be reliable: use a board with a second hardware UART for real traffic."],
    title="Unit NBIoT2: UART pins at 115200 baud (echo demo)",
    sname="nbiot2_uart_echo",
    stext=uart_echo("Unit NBIoT2: shows the UART wiring on PORT C at 115200 baud. AT commands go to the SIM7028.",
                    "The SIM7028 application notes in the docs list the AT commands; this sketch only forwards bytes.", 115200),
    wiring=UART_WIRING,
    interfaces=("UART", "NB-IoT"), category="wireless")

# ------------------------------------------------------------------ 7. GPS SMA
unit(
    cid="m5-unit-gps-sma", name="M5Stack Unit GPS SMA", slug="Unit_GPS_SMA",
    summary="A GNSS Unit with an AT6668 receiver and an SMA antenna connector on PORT C: it sends NMEA-0183 sentences at 115200 baud by default.",
    specs=[("SKU", "U190"), ("SoC", "AT6668"), ("Supported Satellite Systems", "GPS/QZSS/BD2/BD3/GAL/GLO"),
           ("Channels", "50 channels"), ("Communication", "UART communication, default 115200bps@8N1"),
           ("Positioning Accuracy", "<1.5m (CEP50)"), ("Positioning Update Rate", "Up to 10Hz"), ("Protocol", "NMEA0183 4.1"),
           ("Start Time", "Cold Start: 23 seconds, Hot Start: 1 second"), ("Product Size", "71.4 x 24.0 x 8.0mm")],
    size=(71.4, 24.0, 8.0),
    pins=uart_pins(RX_NOTE, TX_NOTE),
    chip=("AT6668 GNSS chip", "The GNSS receiver chip that reads GPS, BDS, Galileo and GLONASS (docs: AT6668)."),
    chip_size=(8.0, 8.0, 1.5), chip_at=(-16.0, 0.0),
    gotchas=["The docs give a cold start of 23 seconds and a hot start of 1 second. Put the antenna outdoors for the first fix.",
             "The docs give 115200 baud 8N1 by default. SoftwareSerial may drop bytes at that rate on an Uno: the sketch reads the sentences anyway, but check for gaps.",
             "The docs give a positioning update rate of up to 10 Hz. The sketch prints whatever rate the module is set to: it does not change the rate."],
    title="Unit GPS SMA: read NMEA sentences at 115200 baud",
    sname="gps_sma_nmea",
    stext=uart_echo("Unit GPS SMA: prints the NMEA sentences from the AT6668 at 115200 baud (the docs' default).",
                    "The docs give NMEA0183 4.1; this sketch only prints what the Unit sends.", 115200),
    wiring=UART_WIRING,
    interfaces=("UART",), category="sensor")

# ------------------------------------------------------------------ 8. UHF RFID
unit(
    cid="m5-unit-uhf-rfid", name="M5Stack Unit UHF-RFID", slug="Unit_UHF-RFID",
    summary="A UHF RFID reader Unit for EPC Gen 2 tags (ISO/IEC 18000-6C) on PORT C: 840 to 960 MHz, a 200-tag buffer and UART at 115200 bps.",
    specs=[("SKU", "U107"), ("Air Interface Protocol", "EPCglobal UHF Class 1 Gen 2 ISO/IEC 18000-6C"),
           ("Operating Frequency Range", "840 ~ 960 MHz"), ("Output Power Range", "18 ~ 26 dBm"), ("Tag Buffer", "200 tags"),
           ("Communication Protocol", "UART (baud rate: 115200bps)"), ("Shell Material", "Plastic (PC)"),
           ("Product Size", "56.0 x 48.0 x 11.5mm")],
    size=(56.0, 48.0, 11.5),
    pins=uart_pins(RX_NOTE, TX_NOTE),
    chip=("UHF RFID reader", "The RFID reader electronics and its antenna on the board (the docs do not name the reader chip)."),
    chip_size=(20.0, 20.0, 2.0), chip_at=(-8.0, 0.0),
    gotchas=["The docs list regions by rule set (FCC, ETSI, China, Japan and others): choose the one that matches where you use it.",
             "The docs give a tag buffer of 200 tags: read the buffer before it fills.",
             "The docs give 115200 bps for the UART: SoftwareSerial may drop bytes at that rate on an Uno."],
    title="Unit UHF-RFID: UART pins at 115200 baud (echo demo)",
    sname="uhf_rfid_uart_echo",
    stext=uart_echo("Unit UHF-RFID: shows the UART wiring on PORT C at 115200 baud. Tag reads come as frames from the reader.",
                    "The docs' reader command list is the reference; this sketch only forwards bytes.", 115200),
    wiring=UART_WIRING,
    interfaces=("UART", "RFID"), category="sensor")

# ------------------------------------------------------------------ 9. LoRaWAN 868
unit(
    cid="m5-unit-lorawan868", name="M5Stack Unit LoRaWAN868", slug="Unit_LoRaWAN868",
    summary="A LoRaWAN Unit for 868 MHz: an ASR6501 LoRa chip with a built-in LoRaWAN v1.0.1 stack, on PORT C with UART at 115200 bps.",
    specs=[("SKU", "U117"), ("Communication Chip", "ASR6501"), ("Operating Frequency", "868MHz"),
           ("LoRaWAN Version", "v1.0.1"), ("Minimum Receive Sensitivity", "-137dBm (SF=12/BW=125KHz)"),
           ("Maximum Transmit Power", "+21dBm"), ("Communication Method", "UART 115200bps"), ("Net Weight", "12.8g"),
           ("Product Size", "71.5 x 24 x 8mm")],
    size=(71.5, 24, 8),
    pins=uart_pins(RX_NOTE, TX_NOTE),
    chip=("ASR6501 LoRa chip", "The LoRa SoC with the LoRaWAN stack (docs: ASR6501)."),
    chip_size=(8.0, 8.0, 1.5), chip_at=(-16.0, 0.0),
    gotchas=["The docs ask you to comply with local radio rules and set the band before use. This Unit is the 868 MHz version.",
             "The docs give the receive sensitivity as -137 dBm at SF=12 and 125 kHz bandwidth (docs): the sketch does not change the spreading factor.",
             "115200 baud is too fast for SoftwareSerial on an Uno to be reliable: use a board with a second hardware UART for real traffic."],
    title="Unit LoRaWAN868: UART pins at 115200 baud (echo demo)",
    sname="lorawan868_uart_echo",
    stext=uart_echo("Unit LoRaWAN868: shows the UART wiring on PORT C at 115200 baud. The docs' AT commands drive the join.",
                    "The docs' AT command list is the reference; this sketch only forwards bytes.", 115200),
    wiring=UART_WIRING,
    interfaces=("UART", "LoRaWAN"), category="wireless")

# ------------------------------------------------------------------ 10. LoRaWAN AS923 (STM32WLE5)
unit(
    cid="m5-unit-lorawan-as923", name="M5Stack Unit LoRaWAN-AS923", slug="Unit_LoRaWAN-AS923",
    summary="A LoRaWAN Unit for the AS923 band (923 to 925 MHz) with an STM32WLE5 radio, supporting LoRaWAN 1.0.3 Class A, B and C and point-to-point, on PORT C at 115200 baud.",
    specs=[("SKU", "U184-AS923"), ("LoRa Solution", "STM32WLE5 @256 KB Flash, 64 KB RAM"), ("Supported Frequency", "AS923 (923-925 MHz)"),
           ("Protocol Support", "LoRaWAN 1.0.3 protocol (Class A, Class B, Class C)"), ("Receiver Sensitivity", "-137 dBm"),
           ("LoRaWAN Activation", "OTAA, ABP"), ("Communication Mode", "LoRaWAN and Point-to-Point (P2P)"),
           ("Communication Range (P2P)", "2300m (125Kbps), 1300m (500Kbps)"),
           ("Interface Type", "UART serial port@default baud rate 115200, supports AT commands"), ("Product Size", "71.4 x 24.0 x 8.0mm")],
    size=(71.4, 24.0, 8.0),
    pins=uart_pins(RX_NOTE, TX_NOTE),
    chip=("STM32WLE5 LoRa radio", "The STM32 with a built-in LoRa radio that runs the LoRaWAN stack (docs: STM32WLE5)."),
    chip_size=(8.0, 8.0, 1.5), chip_at=(-16.0, 0.0),
    gotchas=["The docs give 923 to 925 MHz for AS923. Check that your country uses this band before you join a network.",
             "The docs' P2P range is 2300 m at 125 kbps and 1300 m at 500 kbps: the range is for open ground, not a promise.",
             "The docs' default baud rate is 115200 with AT commands: SoftwareSerial may drop bytes at that rate on an Uno."],
    title="Unit LoRaWAN-AS923: UART pins at 115200 baud (AT echo demo)",
    sname="lorawan_as923_uart_echo",
    stext=uart_echo("Unit LoRaWAN-AS923: shows the UART wiring on PORT C at 115200 baud. The AT commands are in the docs.",
                    "The docs' AT command list is the reference; this sketch only forwards bytes.", 115200),
    wiring=UART_WIRING,
    interfaces=("UART", "LoRaWAN"), category="wireless")
