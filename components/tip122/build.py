"""TIP122 NPN Darlington, TO-220 (style 1: 1 Base, 2 Collector, 3 Emitter). Source: TIP120/121/122 datasheet. Units: mm. TO-220 outline and lead spacing from KiCad TO-220-3_Vertical; pins follow the datasheet."""
import kit, fam
kit.start()
fam.to220(['B', 'C', 'E'], 'TIP122')
kit.export()
