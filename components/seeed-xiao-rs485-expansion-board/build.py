"""Seeed XIAO RS-485 expansion board V1.2 (TP8485E-SR). Units: mm. Z up, board bottom at z=0."""
import kit, fam
kit.start()
P = kit.palette()
BT = 1.6
kit.box("pcb", 40.0, 40.0, BT, 0, 0, 0, kit.mat("pcb_rs485", (0.02, 0.02, 0.025), 0, .5), 0.0)
kit.box("tp8485e", 6.0, 4.0, 1.5, 0, 0, BT, P["ic"], 0.1)
for i, pid in enumerate(["A", "B", "GND_RS485"]):
    x = -12.0 + 6.0 * i
    kit.box("term_rs485", 4.0, 5.0, 5.0, x, -15, BT, P["gold"], 0.2)
    kit.pin_anchor(pid, x, -19, BT + 1.0)
for i, pid in enumerate(["V5", "V12"]):
    x = 6.0 + 6.0 * i
    kit.box("term_power", 4.0, 5.0, 5.0, x, 15, BT, P["gold"], 0.2)
    kit.pin_anchor(pid, x, 19, BT + 1.0)
for i, pid in enumerate(["D2", "D4", "D5"]):
    x = -10.0 + 4.0 * i
    kit.box("xiao_pad", 2.0, 2.0, 1.0, x, 5, BT, P["gold"], 0.05)
    kit.pin_anchor(pid, x, 7.5, BT + 1.0)
kit.part_anchor("rs485_board", 0, 0, BT + 3.0)
kit.export()
