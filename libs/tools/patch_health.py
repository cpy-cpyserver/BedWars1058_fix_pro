"""Rebuild the bundled health fix from an intact sidebar-v1_20_R3-24.2.jar."""
from pathlib import Path
import sys
from zipfile import ZipFile

root = Path(__file__).resolve().parents[1] / "repo/com/andrei1058/spigot/sidebar/sidebar-v1_20_R3"
version = "24.2-health1"
out = root / version / f"sidebar-v1_20_R3-{version}.jar"
out.parent.mkdir(exist_ok=True)
provider = "com/andrei1058/spigot/sidebar/v1_20_R3/ProviderImpl.class"
# sendScore: move aload_2 (player name) before sidebar.getHealthObjective().getName().
# Guard the complete packet construction sequence for this exact release.
before = bytes.fromhex("bb0052 59 2bb60050b900580100 2c 1d0101b7005b")
after = bytes.fromhex("bb0052 59 2c 2bb60050b900580100 1d0101b7005b")
with ZipFile(sys.argv[1]) as source:
    data = source.read(provider)
    if data.count(before) != 1 or source.testzip() is not None:
        raise ValueError("Unexpected sidebar library")
    with ZipFile(out, "w") as target:
        for entry in source.infolist():
            content = data.replace(before, after) if entry.filename == provider else source.read(entry)
            target.writestr(entry, content)
