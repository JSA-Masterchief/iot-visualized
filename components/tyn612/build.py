"""STMicroelectronics TYN612 standard 12 A SCR, TO-220AB (pins K, A, G left to right). Units: mm. TO-220 outline and lead spacing from KiCad TO-220-3_Vertical; pins left to right, tab at the back."""
import kit, fam
kit.start()
fam.to220(['K', 'A', 'G'], 'TYN612')
kit.export()
