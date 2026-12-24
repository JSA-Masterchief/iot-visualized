"""MJE3055T NPN, TO-220. Pin order from the ON Semiconductor datasheet (1 Base, 2 Collector, 3 Emitter). Units: mm. TO-220 outline and lead spacing from KiCad TO-220-3_Vertical; pins follow the datasheet."""
import kit, fam
kit.start()
fam.to220(['B', 'C', 'E'], 'MJE3055')
kit.export()
