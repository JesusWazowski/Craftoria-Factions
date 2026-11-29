"""Exercise binary region cleanup with mixed items and untouched entity data."""
import importlib.util
from pathlib import Path
import struct
import unittest
import tempfile
import sys
from unittest.mock import patch
import zlib

spec = importlib.util.spec_from_file_location("cleanup", Path(__file__).parents[1] / "clear-dropped-pumpkins.py")
cleanup = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cleanup)


def string(value):
    encoded = value.encode()
    return struct.pack(">H", len(encoded)) + encoded


def tag(kind, name, payload):
    return bytes([kind]) + string(name) + payload


def entity(kind="minecraft:item", item="minecraft:pumpkin", passengers=False):
    payload = tag(8, "id", string(kind)) + tag(10, "Item", tag(8, "id", string(item)) + tag(3, "count", struct.pack(">i", 64)) + b"\0")
    if passengers:
        payload += tag(9, "Passengers", b"\x0a" + struct.pack(">i", 1) + entity("minecraft:pig"))
    return payload + b"\0"


def nbt(entries):
    return tag(10, "", tag(3, "DataVersion", struct.pack(">i", 3955)) + tag(9, "Entities", b"\x0a" + struct.pack(">i", len(entries)) + b"".join(entries)) + b"\0")


def region(raw, compression=2):
    compressed = {1: lambda b: cleanup.gzip.compress(b, mtime=0), 2: zlib.compress, 3: lambda b: b}[compression](raw)
    blob = struct.pack(">I", len(compressed) + 1) + bytes([compression]) + compressed
    sectors = (len(blob) + 4095) // 4096
    header = bytearray(8192)
    header[0:4] = ((2 << 8) | sectors).to_bytes(4, "big")
    header[4096:4100] = b"test"
    return bytes(header) + blob + b"\0" * (4096 * sectors - len(blob))


class CleanupTest(unittest.TestCase):
    def test_only_standalone_pumpkin_drops_removed(self):
        preserved = [entity(item="minecraft:diamond"), entity("minecraft:chest_minecart"), entity(passengers=True)]
        revised, count = cleanup.remove_pumpkins(nbt([entity(), *preserved, entity()]))
        self.assertEqual(count, 2)
        self.assertEqual(revised, nbt(preserved))
        self.assertEqual(cleanup.remove_pumpkins(revised), (revised, 0))

    def test_all_supported_compression_and_timestamp_preservation(self):
        for compression in (1, 2, 3):
            with self.subTest(compression=compression):
                original = region(nbt([entity(), entity(item="minecraft:diamond")]), compression)
                revised, count, chunks = cleanup.process_region(original)
                self.assertEqual(count, 1)
                self.assertEqual(chunks, [{"slot": 0, "removed_entity_stacks": 1}])
                self.assertEqual(revised[4096:4100], b"test")
                self.assertEqual(cleanup.process_region(revised), (revised, 0, []))

    def test_unrelated_region_is_byte_identical(self):
        original = region(nbt([entity(item="minecraft:diamond")]))
        self.assertEqual(cleanup.process_region(original), (original, 0, []))

    def test_corrupt_and_external_regions_rejected(self):
        good = region(nbt([entity()]))
        for bad in (good[:-1], good[:8196] + b"\x82" + good[8197:]):
            with self.assertRaises(ValueError):
                cleanup.process_region(bad)

    def test_dry_run_and_apply_with_original_backup(self):
        with tempfile.TemporaryDirectory() as temp:
            world = Path(temp) / "world"
            (world / "entities").mkdir(parents=True)
            (world / "level.dat").write_bytes(b"untouched world metadata")
            (world / "session.lock").write_bytes(b"abc")
            file = world / "entities/r.0.0.mca"
            original = region(nbt([entity(), entity(item="minecraft:diamond")]))
            file.write_bytes(original)
            with patch.object(sys, "argv", ["cleanup", str(world)]):
                cleanup.main()
            self.assertEqual(file.read_bytes(), original)
            self.assertEqual(list(Path(temp).glob("pumpkin-cleanup-backup-*")), [])
            with patch.object(sys, "argv", ["cleanup", str(world), "--apply"]):
                cleanup.main()
            backup, = Path(temp).glob("pumpkin-cleanup-backup-*")
            self.assertEqual((backup / file.name).read_bytes(), original)
            self.assertEqual(cleanup.process_region(file.read_bytes())[1], 0)
            self.assertEqual((world / "level.dat").read_bytes(), b"untouched world metadata")


if __name__ == "__main__":
    unittest.main()
