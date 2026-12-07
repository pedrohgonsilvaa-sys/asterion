from pathlib import Path


def test_operational_source_authority_copy_matches_repository_root():
    repository_root = Path(__file__).resolve().parents[1]
    root_copy = (repository_root / "SOURCE_AUTHORITY.md").read_bytes()
    documentation_copy = (repository_root / "docs" / "SOURCE_AUTHORITY.md").read_bytes()

    assert documentation_copy == root_copy


def test_declared_sha256_matches_the_real_file_for_cited_root_documents():
    import hashlib
    import re

    repository_root = Path(__file__).resolve().parents[1]
    lines = (repository_root / "SOURCE_AUTHORITY.md").read_text(encoding="utf-8").splitlines()
    checked = []
    for index, line in enumerate(lines):
        declared = re.match(r"SHA-256 verificado: `([0-9a-f]{64})`", line)
        if declared is None:
            continue
        # The file name is the first backticked .md path on the "Arquivo" line just above.
        filename = re.search(r"`([^`]+\.md)`", lines[index - 1])
        assert filename is not None, f"linha {index + 1}: sem arquivo acima do SHA-256"
        if "/" in filename.group(1):
            # Specs under docs/ are not covered here: their declared hashes predate this check
            # and any divergence needs the author's decision, not a silent rewrite.
            continue
        # The declared hash is of the LF content (the git blob): a Windows checkout in CRLF
        # must hash the same as the Linux CI.
        content = (repository_root / filename.group(1)).read_bytes().replace(b"\r\n", b"\n")
        actual = hashlib.sha256(content).hexdigest()
        assert actual == declared.group(1), f"{filename.group(1)} (linha {index + 1})"
        checked.append(filename.group(1))
    assert "ASTERION_CONTRATO_GLOBAL_WEAPON_METADATA_v1.2.0_FINAL.md" in checked
    assert "ASTERION_GDD_Estrutural_v1.8.0_Fonte_Mestra.md" in checked
