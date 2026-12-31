"""Batch wireless_10: the external-antenna (U.FL connector) versions of four Espressif modules that are already in batch_wireless_2:
ESP32-WROOM-32UE, ESP32-S3-WROOM-1U, ESP32-C3-WROOM-02U, ESP32-C6-WROOM-1U. Same datasheets, same pin tables; the U variants
drop the PCB antenna for a connector and are shorter (sizes from each datasheet's series comparison table)."""
import copy
import batch_wireless_2 as W2

CALLS = {}
_real = W2.esp_module


def _rec(cid, name, *a, **k):
    CALLS[cid] = (cid, name, a, k)
    return cid


def build_all():
    W2.esp_module = _rec
    W2.build_all()
    W2.esp_module = _real
    variants = [
        ("esp32-wroom-32e", "esp32-wroom-32ue", "ESP32-WROOM-32UE (Wi-Fi + Bluetooth module, antenna connector)", "ESP32-WROOM-32UE", (18.0, 19.2, 3.2), "ESP32-WROOM-32UE"),
        ("esp32-s3-wroom-1", "esp32-s3-wroom-1u", "ESP32-S3-WROOM-1U (Wi-Fi + Bluetooth LE module, antenna connector)", "ESP32-S3-WROOM-1U", (18.0, 19.2, 3.2), "ESP32-S3-WROOM-1U"),
        ("esp32-c3-wroom-02", "esp32-c3-wroom-02u", "ESP32-C3-WROOM-02U (Wi-Fi + Bluetooth LE module, antenna connector)", "ESP32-C3-WROOM-02U", (18.0, 14.3, 3.2), "ESP32-C3-WROOM-02U"),
        ("esp32-c6-wroom-1", "esp32-c6-wroom-1u", "ESP32-C6-WROOM-1U (Wi-Fi 6 + BLE + 802.15.4 module, antenna connector)", None, (18.0, 19.2, 3.2), (-9.0, -12.75, 9.0, 6.45)),
        ("esp32-c6-mini-1", "esp32-c6-mini-1u", "ESP32-C6-MINI-1U (small Wi-Fi 6 + BLE + 802.15.4 module, antenna connector)", None, (13.2, 12.5, 2.4), (-6.6, -5.6, 6.6, 6.9)),
        ("esp32-c3-mini-1", "esp32-c3-mini-1u", "ESP32-C3-MINI-1U (small Wi-Fi + Bluetooth LE module, antenna connector)", None, (13.2, 12.5, 2.4), (-6.6, -5.6, 6.6, 6.9)),
        ("esp32-h2-mini-1", "esp32-h2-mini-1u", "ESP32-H2-MINI-1U (Bluetooth LE + Zigbee + Thread module, antenna connector)", None, (13.2, 12.5, 2.4), (-6.6, -5.6, 6.6, 6.9)),
        ("esp32-s3-mini-1", "esp32-s3-mini-1u", "ESP32-S3-MINI-1U (small Wi-Fi + Bluetooth LE module, antenna connector)", None, (15.4, 15.4, 2.4), (-7.7, -10.25, 7.7, 5.15)),
    ]
    for base, cid, name, fp, dims, label in variants:
        _, _, a, k = CALLS[base]
        k = copy.deepcopy(k)
        a = list(copy.deepcopy(a))
        # positional: table, fp, ds_url, ds_label, ds_used, fqbn, led, led_pad, summary, interfaces, specs, gotchas, strap, strap_text, strap_defaults
        if fp:
            a[1] = fp
        a[8] = a[8].split(":")[0] if False else a[8]
        k["dims"] = dims
        k["ant_kind"] = "ufl"
        specs = [list(r) for r in a[10]]
        for r in specs:
            if r[0] == "Size":
                r[1] = f"{dims[0]} x {dims[1]} x {dims[2]} mm (datasheet series comparison table, U version)"
        specs.append(["Antenna", "external antenna through a connector instead of the PCB antenna (datasheet features)"])
        a[10] = specs
        a[8] = ("The U version of the " + name.split(" ")[0].replace("U", "", 1) + " module: the same chip, the same pin table and the same pads, but the PCB antenna is replaced by an antenna connector, so the board is shorter. " + "The radio features are the same as on the PCB-antenna version.")
        a[11] = list(a[11]) + ["The antenna connector (U.FL type) replaces the PCB antenna: there is no radio performance without an antenna plugged in, and the keep-out zone of the PCB-antenna version does not apply (datasheet note under the pin layout)."]
        k["parts_text"] = {
            "can": ("Metal shield can", "The shield over the chip, the SPI flash and the crystal."),
            "antenna": ("Antenna connector", "The small coaxial connector for an external antenna. Plug the antenna in before powering the module."),
            "pads": ("Castellated edge pads", "The same numbered pads as the PCB-antenna module, pin 1 at the top left."),
        }
        k["pad_note"] = k.get("pad_note", "") + " (U version footprint)"
        k["model_note_extra"] = "The U.FL connector body is a simple block placed above the shield can edge; its exact position and the can edge are approximate. " + k.get("model_note_extra", "")
        if isinstance(label, tuple):
            k["body_override"] = label
        else:
            k["body_override"] = None if k.get("manual_pads") is None else k.get("body_override")
        _real(cid, name, *a, **k)


if __name__ == "__main__":
    build_all()
