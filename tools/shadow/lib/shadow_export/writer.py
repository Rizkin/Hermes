"""Idempotent, atomic, LF/UTF-8 writer for the vault export. Never touches anything outside out_root."""
import os


def _inside(root, path):
    root = os.path.realpath(root)
    p = os.path.realpath(path)
    return p == root or p.startswith(root + os.sep)


def sync(files, out_root, delete_scope=(), dry_run=False, keep=()):
    """files: {relpath: text}. Relpaths are relative to the PARENT of out_root's name (they start with 'Shadow_work/').

    out_root is the Shadow_work directory itself; the 'Shadow_work/' prefix is stripped.
    delete_scope: sub-folders (e.g. 'Sessions','Days') where *.md files not in `files` or `keep` are removed.
    Returns counts.
    """
    out_root = os.path.abspath(out_root)
    prefix = os.path.basename(out_root.rstrip(os.sep)) + "/"
    stats = {"written": 0, "unchanged": 0, "deleted": 0}

    def local(rel):
        assert rel.startswith(prefix), rel
        return os.path.join(out_root, *rel[len(prefix):].split("/"))

    wanted = set()
    for rel, text in files.items():
        path = local(rel)
        if not _inside(out_root, path):
            raise ValueError(f"refusing path outside out_root: {rel}")
        wanted.add(os.path.realpath(path))
        data = text.replace("\r\n", "\n").encode("utf-8")
        try:
            with open(path, "rb") as f:
                if f.read() == data:
                    stats["unchanged"] += 1
                    continue
        except FileNotFoundError:
            pass
        stats["written"] += 1
        if dry_run:
            continue
        os.makedirs(os.path.dirname(path), exist_ok=True)
        tmp = path + ".tmp~"
        with open(tmp, "wb") as f:
            f.write(data)
        os.replace(tmp, path)
    for rel in keep:
        wanted.add(os.path.realpath(local(rel)))
    for scope in delete_scope:
        base = os.path.join(out_root, scope)
        for dp, _dn, fn in os.walk(base):
            for name in fn:
                p = os.path.join(dp, name)
                if name.endswith(".md") and os.path.realpath(p) not in wanted and _inside(out_root, p):
                    stats["deleted"] += 1
                    if not dry_run:
                        os.remove(p)
        if not dry_run:  # prune empty dirs
            for dp, dn, fn in sorted(os.walk(base), reverse=True):
                if dp != base and not os.listdir(dp):
                    os.rmdir(dp)
    return stats
