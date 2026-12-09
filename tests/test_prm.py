import pytest

from s1_patches import Pattern
from s1_patches.cli import main
from s1_patches.params import CC_NAMES, PARAMS, display
from s1_patches.prm import note_name, pack_name, unpack_name
from s1_patches.survey import DEFAULT_FILE, SAMPLES

needs_samples = pytest.mark.skipif(not DEFAULT_FILE.exists(), reason="samples/ is local-only (not in git)")
SAMPLE_FILES = sorted(SAMPLES.rglob("*.PRM"))


@needs_samples
def test_default_layout():
    p = Pattern.read(DEFAULT_FILE)
    assert (len(p.header), len(p.notes), len(p.motion)) == (113, 64, 512)
    assert list(p.motion) == [s * 10 + sub for s in range(1, 65) for sub in range(1, 9)]
    assert set(p.header) == set(PARAMS)
    assert all(int(PARAMS[k]["DEFAULT"]) == v for k, v in p.header.items())


@needs_samples
@pytest.mark.parametrize("path", SAMPLE_FILES, ids=lambda f: str(f.relative_to(SAMPLES)))
def test_round_trip_is_byte_exact(path):
    assert Pattern.read(path).to_text() == path.read_text()


def test_parse_rejects_malformed_line():
    with pytest.raises(ValueError, match="line 2"):
        Pattern.parse("LENG\t= 16\nGARBAGE\n")


def test_display_decoders():
    # (raw, display) readings taken on the device for OSC_CHOP_COMB (FORMAT.md)
    for raw, shown in [(7, 1.0), (22, 2.9), (49, 6.2), (59, 7.5), (135, 17.0), (246, 30.9), (255, 32.0)]:
        assert display("OSC_CHOP_COMB", raw) == shown
    assert display("OSC_DRAW_P1", 25700) == (100, 100)
    assert display("OSC_DRAW_P1", 40092) == (-100, -100)
    assert display("LFO_RATE", 21, {"LFO_SYNC": 1}) == "1_16"
    assert display("LFO_RATE", 120, {"LFO_SYNC": 0}) == 120
    assert display("MOTION_CC1", 74) == "VCF_CUTOFF"
    assert display("TEMPO", 12050) == 120.5
    assert display("RISER_SHAPE", -100) == 0 and display("RISER_SHAPE", 0) == 100
    assert note_name(60) == "C4"


def test_cc_numbers_unique():
    ccs = [d["CC"] for d in PARAMS.values() if "CC" in d]
    assert len(ccs) == len(set(ccs))
    assert CC_NAMES[1] == "Modulation wheel"


@needs_samples
def test_diff_of_identical_files_is_clean(capsys):
    assert main(["diff", str(DEFAULT_FILE), str(DEFAULT_FILE)]) == 0
    assert "0 differing lines" in capsys.readouterr().out


@needs_samples
def test_diff_against_folder(capsys):
    folder = SAMPLES / "S-1 Factory BACKUP"
    assert main(["diff", str(DEFAULT_FILE), str(folder)]) == 1  # bank 1 holds the factory presets
    out = capsys.readouterr().out
    assert out.count("## S1_PTN") == 64
    assert "## S1_PTN4-16.PRM\n0 differing lines" in out  # initialized slot == Default


RESULTS = SAMPLES.parent / "pairs" / "session1" / "results"


@pytest.mark.skipif(not RESULTS.exists(), reason="export session 1 results not present")
def test_session1_show_decodes_substeps_and_prob(capsys):
    main(["show", str(RESULTS / "S1_PTN4-08.PRM")])
    out = capsys.readouterr().out
    assert "substep=ooxx" in out and "substep=_oo_" in out
    main(["show", str(RESULTS / "S1_PTN4-07.PRM")])
    assert "prob=0%" in capsys.readouterr().out


def test_pack_name_round_trip():
    values = pack_name("ULTIMATE BASS 03")
    assert len(values) == 11 and max(values) < 32768
    assert unpack_name(values) == "ULTIMATE BASS 03"
    with pytest.raises(ValueError):
        pack_name("x" * 23)


@needs_samples
def test_import_tests_files(tmp_path):
    assert main(["import-tests", str(tmp_path)]) == 0
    a, b = sorted((tmp_path / "A").iterdir()), sorted((tmp_path / "B").iterdir())
    assert (len(a), len(b)) == (5, 6)
    assert (tmp_path / "A" / "S1_PTN2-01.PRM").read_text() == DEFAULT_FILE.read_text()
    named = Pattern.read(tmp_path / "A" / "S1_PTN2-03.PRM")
    assert unpack_name([named.header[f"PRM{i}"] for i in range(1, 12)]) == "ULTIMATE BASS 03"
    assert named.header["TEMPO"] == 10300
    missing = (tmp_path / "B" / "S1_PTN2-04.PRM").read_text().splitlines()
    assert len(missing) == 687 and not any(ln.startswith("DELAY_TIME") for ln in missing)
