"""onsemi MJE340 (MJE340/D Rev 15), TO-225 case 77-09 style 1. Units: mm. Front view, leads down, pin 1 on the left. Body 7.6 wide x 2.7 thick x 10.85 tall and lead pitch 2.29 mm from the
onsemi case 77-09 table (mid of min and max); lead length 15.5 mm. The tab is the collector, as pin 2."""
import kit
kit.start()
P = kit.palette()
body = kit.box("body", 7.6, 2.7, 10.85, 0, 0, 0, P["ic"], 0.12)
kit.box("tab", 7.4, 0.3, 4.2, 0, 1.25, 6.6, P["steel"], 0.05)
kit.text('MJE340', 0.9, 0, -1.4, 4.0, P["silk"], 0)
kit.part_anchor("die", 0, -1.4, 7.5)
kit.part_anchor("tab", 0, 1.45, 9.5)
for pid, x in (("E", -2.29), ("C", 0.0), ("B", 2.29)):
    kit.box("lead_" + pid, 0.7, 0.45, 15.5, x, 0, -15.5, P["tin"])
    kit.pin_anchor(pid, x, 0, -17.5)
kit.export()
