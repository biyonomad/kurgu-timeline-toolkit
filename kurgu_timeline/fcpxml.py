import json
import xml.etree.ElementTree as ET
from pathlib import Path

FPS = 30

def rt(t):
    return f"{max(0, round(float(t) * FPS))}/{FPS}s"


def build(wd, title="Kurgu Stüdyo"):
    wd = Path(wd)
    tl = json.loads((wd / "timeline.json").read_text())
    meta = json.loads((wd / "meta.json").read_text())
    W, H, total, ivs = tl["W"], tl["H"], tl["total"], tl["intervals"]
    root = ET.Element("fcpxml", version="1.10")
    res = ET.SubElement(root, "resources")
    ET.SubElement(res, "format", id="f1", frameDuration=f"1/{FPS}s", width=str(W), height=str(H))
    ids = iter(range(2, 10 ** 6))

    def asset(path, dur, video, audio, name):
        aid = f"r{next(ids)}"
        a = ET.SubElement(res, "asset", id=aid, name=name, start="0s", duration=rt(dur),
                          hasVideo="1" if video else "0", hasAudio="1" if audio else "0")
        if video:
            a.set("format", "f1")
        if audio:
            a.set("audioSources", "1")
            a.set("audioChannels", "1" if "voice" in name else "2")
            a.set("audioRate", "48000")
        ET.SubElement(a, "media-rep", kind="original-media", src=Path(path).resolve().as_uri())
        return aid

    src_dur = float(meta.get("duration") or 0)
    vid = asset(wd / "proxy.mp4", src_dur, True, False, "kaynak (proxy)")
    voice = wd / "voice48.wav" if (wd / "voice48.wav").exists() else wd / "ham_ses.wav"
    aud = asset(voice, src_dur, False, True, "voice temiz ses") if voice.exists() else None
    mix = asset(wd / "mix.wav", total, False, True, "tam miks") if (wd / "mix.wav").exists() else None
    plates = []
    for b in tl.get("broll") or []:
        f = b.get("file")
        if f and Path(f).exists():
            plates.append((b, asset(f, b["dur"], True, False, f"G{b['i']} {b['template']}")))

    lib = ET.SubElement(root, "library")
    ev = ET.SubElement(lib, "event", name="Kurgu Stüdyo")
    pr = ET.SubElement(ev, "project", name=title)
    seq = ET.SubElement(pr, "sequence", format="f1", duration=rt(total), tcStart="0s", tcFormat="NDF",
                        audioLayout="stereo", audioRate="48k")
    spine = ET.SubElement(seq, "spine")
    clips = []
    for k, iv in enumerate(ivs):
        d = iv["out_e"] - iv["out_s"]
        c = ET.SubElement(spine, "asset-clip", ref=vid, name=f"P{k + 1} {iv.get('label') or ''}".strip(),
                          offset=rt(iv["out_s"]), start=rt(iv["src_s"]), duration=rt(d), format="f1")
        if iv.get("speed", 1) != 1:
            ET.SubElement(c, "note").text = f"Hızlandırılmış ×{iv['speed']} (finalde)"
        z = float(iv.get("zoom") or 1)
        if abs(z - 1) > 1e-3:
            ET.SubElement(c, "adjust-transform", scale=f"{z:.3f} {z:.3f}")
        if aud and iv.get("speed", 1) == 1:
            ET.SubElement(c, "asset-clip", ref=aud, lane="-1", offset=rt(iv["src_s"]), start=rt(iv["src_s"]),
                          duration=rt(d), name="konuşma")
        clips.append((iv, c))

    def parent(t):
        for iv, c in clips:
            if iv["out_s"] - 1e-3 <= t < iv["out_e"]:
                return iv, c
        return clips[-1] if clips else (None, None)

    if mix and clips:
        iv, c = clips[0]
        ET.SubElement(c, "asset-clip", ref=mix, lane="-2", offset=rt(iv["src_s"]), start="0s", duration=rt(total),
                      name="tam miks (referans, kapalı)", enabled="0")
    for b, aid in plates:
        iv, c = parent(b["start"])
        if c is None:
            continue
        local = iv["src_s"] + (b["start"] - iv["out_s"]) * iv.get("speed", 1)
        ET.SubElement(c, "asset-clip", ref=aid, lane="1", offset=rt(local), start="0s", duration=rt(b["dur"]),
                      name=f"G{b['i']} {b['template']}", format="f1")
    ET.indent(root)
    return '<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE fcpxml>\n' + ET.tostring(root, encoding="unicode") + "\n"

def main():
    import argparse
    parser = argparse.ArgumentParser(description="Generate FCPXML on standard output from a local Kurgu project.")
    parser.add_argument("project", type=Path)
    parser.add_argument("--title", default="Kurgu")
    args = parser.parse_args()
    try:
        xml = build(args.project, args.title)
    except (OSError, ValueError, TypeError, KeyError) as error:
        parser.exit(2, f"Invalid project: {error}\n")
    print(xml, end="")

if __name__ == "__main__":
    main()
