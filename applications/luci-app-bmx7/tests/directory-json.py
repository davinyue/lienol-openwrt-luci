#!/usr/bin/env python3
"""Run with Python 3 and ucode (including the fs module) on PATH."""
import json
import os
from pathlib import Path
import subprocess
import tempfile

cgi = Path(__file__).resolve().parents[1] / "root/www/cgi-bin/bmx7-info"


def query(key):
    return subprocess.check_output(["sh", str(cgi), "-s", key], env=env)


with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp) / "runtime"
    root.mkdir()
    env = dict(os.environ, PATH=tmp + ":" + os.environ["PATH"], BMX_TEST_DIR=str(root))
    uci = Path(tmp) / "uci"
    uci.write_text('#!/bin/sh\necho "$BMX_TEST_DIR"\n')
    uci.chmod(0o755)

    pidof = Path(tmp) / "pidof"
    for command in ["exit 1", "echo 99999999"]:
        pidof.write_text("#!/bin/sh\n" + command + "\n")
        pidof.chmod(0o755)
        assert json.loads(query("info")) == {"info": [{"status": ""}, {"interfaces": ""}, {"links": ""}]}
        assert json.loads(query("neighbours")) == {"neighbours": [{"originators": []}, {"descriptions": []}]}
    (root / "status").write_text("{")
    assert json.loads(query("info"))["info"][0] == {"status": ""}
    (root / "status").write_text('{"status":"up"}')
    assert json.loads(query("info"))["info"][0] == {"status": "up"}

    key = 'nodes"\\test'
    folder = root / key
    folder.mkdir()
    assert json.loads(query(key)) == {key: []}
    assert json.loads(query(key + "/all")) == []
    values = ['alpha"\\beta\tline\nnext', "中文"]
    for i, value in enumerate(values):
        (folder / str(i)).write_text(value + "\n")
        assert json.loads(query(key)) == {key: [{"name": v} for v in values[:i+1]]}

    objects = [{"name": v} for v in values]
    for p in folder.iterdir():
        p.unlink()
    for i, obj in enumerate(objects):
        (folder / str(i)).write_text(json.dumps(obj))
        assert json.loads(query(key + "/all")) == objects[:i+1]

    outside = Path(tmp) / "outside"
    outside.write_text('{"outside":true}')
    (folder / "link").symlink_to(outside)
    (folder / "partial").write_text("{")
    assert json.loads(query(key + "/all")) == objects
    assert not query("../outside")
    assert not query(key + "/link")
    assert json.loads(query(key + "/0")) == objects[0]
    print("PASS directory JSON, /all, file and containment checks")
