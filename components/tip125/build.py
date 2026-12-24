"""TIP125 PNP Darlington, TO-220 (pin order from the TIP120 family datasheet, style 1). Units: mm. TO-220 outline and lead spacing from KiCad TO-220-3_Vertical; pins follow the datasheet."""
import kit, fam
kit.start()
fam.to220(['B', 'C', 'E'], 'TIP125')
kit.export()
