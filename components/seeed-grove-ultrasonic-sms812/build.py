"""Seeed ultrasonic radar SMS812 (UART, 4-pin PH1.0 connector). Units: mm. Z up, board bottom at z=0."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
kit.box("pcb", 20.0, 20.0, BT, 0, 0, 0, kit.mat("pcb_sms812", (0.03, 0.14, 0.42), 0, .5), 0.0)
kit.box("radar_transducer", 12.0, 12.0, 4.0, 0, 0, BT, P["white"], 0.2)
for i, pid in enumerate(["GND", "TX", "RX", "VCC"]):
    x = -4.5 + 3.0 * i
    kit.box("ph_pin", 0.6, 0.6, 3.0, x, -8.0, BT + 0.2, P["gold"], 0.05)
    kit.pin_anchor(pid, x, -11.0, BT + 1.0)
kit.part_anchor("sms812_radar", 0, 0, BT + 5.0)
kit.export()
