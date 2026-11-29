"""Offline Java 1.21 entity-region cleanup. Dry run unless --apply is supplied.

Requires Python 3.10+ and a stopped Minecraft server. Removes only standalone
minecraft:item entities whose Item.id is minecraft:pumpkin. Never edits terrain,
containers, player data, or passengers. Every changed region is backed up first.
"""
import argparse
import gzip
import json
import os
from pathlib import Path
import shutil
import struct
import tempfile
import time
import zlib
from contextlib import contextmanager


class NbtReader:
    def __init__(self, data):
        self.data, self.pos = data, 0

    def take(self, size):
        if size < 0 or self.pos + size > len(self.data):
            raise ValueError("Truncated or invalid NBT")
        result = self.data[self.pos:self.pos + size]
        self.pos += size
        return result

    def number(self, fmt):
        return struct.unpack(fmt, self.take(struct.calcsize(fmt)))[0]

    def string(self):
        # Names/IDs we compare are ASCII; decoding other names is unnecessary.
        return self.take(self.number(">H"))

    def payload(self, kind, depth=0):
        if depth > 512:
            raise ValueError("NBT depth exceeds safety limit")
        start = self.pos
        value = None
        sizes = {1: 1, 2: 2, 3: 4, 4: 8, 5: 4, 6: 8}
        if kind in sizes:
            self.take(sizes[kind])
        elif kind in (7, 11, 12):
            count = self.number(">i")
            if count < 0:
                raise ValueError("Negative NBT array length")
            self.take(count * {7: 1, 11: 4, 12: 8}[kind])
        elif kind == 8:
            value = self.string()
        elif kind == 9:
            item_kind = self.number(">B")
            count = self.number(">i")
            if count < 0 or count > len(self.data) or (item_kind == 0 and count):
                raise ValueError("Invalid NBT list")
            value = (item_kind, [self.payload(item_kind, depth + 1) for _ in range(count)])
        elif kind == 10:
            value = {}
            while True:
                item_kind = self.number(">B")
                if not item_kind:
                    break
                name = self.string()
                if name in value:
                    raise ValueError("Duplicate NBT name")
                value[name] = self.payload(item_kind, depth + 1)
        else:
            raise ValueError(f"Unsupported NBT tag {kind}")
        return kind, start, self.pos, value


def child(tag, name):
    return tag[3].get(name) if tag and tag[0] == 10 else None


def text(tag):
    return tag[3] if tag and tag[0] == 8 else None


def remove_pumpkins(data):
    reader = NbtReader(data)
    if reader.number(">B") != 10:
        raise ValueError("Expected root compound")
    reader.string()
    root = reader.payload(10)
    if reader.pos != len(data):
        raise ValueError("Unexpected data after NBT root")
    entities = child(root, b"Entities")
    if not entities:
        return data, 0
    if entities[0] != 9 or entities[3][0] != 10:
        raise ValueError("Expected compound entity list")
    entries = entities[3][1]
    kept = []
    for entity in entries:
        dropped = text(child(entity, b"id")) == b"minecraft:item"
        pumpkin = text(child(child(entity, b"Item"), b"id")) == b"minecraft:pumpkin"
        # Do not erase unusual passenger trees along with an item entity.
        passengers = child(entity, b"Passengers")
        has_passengers = passengers and (passengers[0] != 9 or passengers[3][1])
        if not (dropped and pumpkin and not has_passengers):
            kept.append(data[entity[1]:entity[2]])
    removed = len(entries) - len(kept)
    if not removed:
        return data, 0
    replacement = b"\x0a" + struct.pack(">i", len(kept)) + b"".join(kept)
    return data[:entities[1]] + replacement + data[entities[2]:], removed


def process_region(data):
    if len(data) < 8192 or len(data) % 4096:
        raise ValueError("Invalid region length")
    header = bytearray(data[:8192])
    output = bytearray(header)
    total = 0
    chunks = []
    occupied = {0, 1}
    for index in range(1024):
        loc = int.from_bytes(data[index * 4:index * 4 + 4], "big")
        if not loc:
            continue
        offset, sectors = loc >> 8, loc & 255
        if offset < 2 or not sectors or (offset + sectors) * 4096 > len(data):
            raise ValueError("Invalid chunk allocation")
        allocated = set(range(offset, offset + sectors))
        if occupied.intersection(allocated):
            raise ValueError("Overlapping chunk allocation")
        occupied.update(allocated)
        start = offset * 4096
        length = struct.unpack(">I", data[start:start + 4])[0]
        if length < 1 or length + 4 > sectors * 4096:
            raise ValueError("Invalid chunk size")
        compression = data[start + 4]
        if compression not in (1, 2, 3):
            raise ValueError("Unsupported/external chunk compression; no changes made to this region")
        compressed = data[start + 5:start + 4 + length]
        raw = {1: gzip.decompress, 2: zlib.decompress, 3: lambda b: b}[compression](compressed)
        changed, removed = remove_pumpkins(raw)
        blob = data[start:start + length + 4]
        if removed:
            compressed = {1: lambda b: gzip.compress(b, mtime=0), 2: zlib.compress, 3: lambda b: b}[compression](changed)
            blob = struct.pack(">I", len(compressed) + 1) + bytes([compression]) + compressed
            total += removed
            chunks.append({"slot": index, "removed_entity_stacks": removed})
        count = (len(blob) + 4095) // 4096
        if count > 255:
            raise ValueError("Chunk too large for internal region storage")
        header[index * 4:index * 4 + 4] = ((len(output) // 4096 << 8) | count).to_bytes(4, "big")
        output.extend(blob)
        output.extend(b"\0" * (count * 4096 - len(blob)))
    output[:8192] = header
    return bytes(output) if total else data, total, chunks


@contextmanager
def world_lock(world):
    # Minecraft holds a native file lock here while the world is open.
    with (world / "session.lock").open("r+b") as lock:
        try:
            if os.name == "nt":
                import msvcrt
                msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.lockf(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            raise RuntimeError("World is locked: stop Minecraft and its automatic start schedule first") from exc
        try:
            yield
        finally:
            lock.seek(0)
            if os.name == "nt":
                msvcrt.locking(lock.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                fcntl.lockf(lock.fileno(), fcntl.LOCK_UN)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("world", type=Path, help="Path to the stopped server's world directory")
    parser.add_argument("--apply", action="store_true", help="Back up and remove dropped pumpkin entities")
    args = parser.parse_args()
    world = args.world.resolve(strict=True)
    if not (world / "level.dat").is_file():
        parser.error("Not a world directory: level.dat missing")
    # Overworld only. Other dimensions and terrain region/ files are never visited.
    entity_dir = (world / "entities").resolve(strict=True)
    if entity_dir.parent != world:
        parser.error("Refusing redirected entities directory")
    with world_lock(world):
        plan = []
        for file in sorted(entity_dir.glob("r.*.*.mca")):
            if file.is_symlink():
                raise ValueError("Refusing symlink region")
            _, count, chunks = process_region(file.read_bytes())
            if count:
                plan.append({"file": file.name, "removed_entity_stacks": count, "chunks": chunks})
        print(json.dumps({"mode": "APPLY" if args.apply else "DRY RUN", "regions": plan,
                          "total_entity_stacks": sum(p["removed_entity_stacks"] for p in plan)}, indent=2))
        if not args.apply or not plan:
            return
        backup = world.parent / ("pumpkin-cleanup-backup-" + time.strftime("%Y%m%d-%H%M%S"))
        backup.mkdir(exist_ok=False)
        # Complete every backup before modifying the first region.
        for entry in plan:
            shutil.copy2(entity_dir / entry["file"], backup / entry["file"])
        (backup / "manifest.json").write_text(json.dumps({"world": str(world), "regions": plan}, indent=2), encoding="utf-8")
        print(f"Backup: {backup}", flush=True)
        for entry in plan:
            file = entity_dir / entry["file"]
            original = (backup / file.name).read_bytes()
            if file.read_bytes() != original:
                raise RuntimeError("Region changed after backup; refusing overwrite")
            revised, count, _ = process_region(original)
            if count != entry["removed_entity_stacks"]:
                raise RuntimeError("Cleanup count changed")
            with tempfile.NamedTemporaryFile(dir=entity_dir, suffix=".tmp", delete=False) as temp:
                temp.write(revised)
                temp.flush()
                os.fsync(temp.fileno())
                temp_name = temp.name
            os.replace(temp_name, file)
        print("Cleanup complete. Keep the backup until the farm is repaired and the world is verified.")


if __name__ == "__main__":
    main()
