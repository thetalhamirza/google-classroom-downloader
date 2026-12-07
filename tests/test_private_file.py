import stat
from pathlib import Path

from classroom_downloader.paths import write_private_text


def test_private_text_is_atomic_and_owner_only(tmp_path: Path):
    path = tmp_path / "nested" / "token.json"
    write_private_text(path, "secret")
    assert path.read_text() == "secret"
    assert stat.S_IMODE(path.stat().st_mode) == 0o600
    assert not path.with_name("token.json.tmp").exists()
