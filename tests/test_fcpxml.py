import json
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from kurgu_timeline.fcpxml import build


class FCPXMLTests(unittest.TestCase):
    def test_original_xml_exports_clip_and_audio_roles(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "voice48.wav").touch()
            (root / "mix.wav").touch()
            (root / "meta.json").write_text('{"duration": 12}')
            intervals = [
                dict(src_s=0, out_s=0, out_e=3, speed=1, zoom=1.2),
                dict(src_s=6, out_s=3, out_e=5, speed=2),
            ]
            (root / "timeline.json").write_text(json.dumps(dict(W=1920, H=1080, total=5, intervals=intervals)))
            xml = ET.fromstring(build(root, "Fixture & cue"))
            self.assertEqual(xml.tag, "fcpxml")
            self.assertEqual(xml.find(".//project").get("name"), "Fixture & cue")
            clips = xml.findall(".//spine/asset-clip")
            self.assertEqual(len(clips), 2)
            self.assertIsNotNone(clips[0].find("./adjust-transform"))
            self.assertEqual(clips[0].find("./asset-clip").get("lane"), "-1")
            self.assertIsNotNone(clips[1].find("./note"))
