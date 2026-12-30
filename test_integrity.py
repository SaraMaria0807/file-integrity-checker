from integrity import scan, compare

def test_detects_modified_added_deleted(tmp_path):
    (tmp_path / "a.txt").write_text("hello")
    (tmp_path / "b.txt").write_text("world")
    old = scan(tmp_path)

    (tmp_path / "a.txt").write_text("changed")   # modified
    (tmp_path / "b.txt").unlink()                # deleted
    (tmp_path / "c.txt").write_text("new")       # added
    new = scan(tmp_path)

    added, modified, deleted = compare(old, new)
    assert added == ["c.txt"]
    assert modified == ["a.txt"]
    assert deleted == ["b.txt"]

def test_no_changes(tmp_path):
    (tmp_path / "a.txt").write_text("hello")
    old = scan(tmp_path)
    assert compare(old, scan(tmp_path)) == ([], [], [])