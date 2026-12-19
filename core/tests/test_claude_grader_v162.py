"""v1.6.2 (Sếp quyết 2026-12-19): người chấm model claude-* chạy qua claude -p thay agy (agy 1.6.0 gỡ gemini-4-neon-*)."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))


def test_claude_spec():
    import gemini_run as g
    assert g.claude_spec('claude-opus-5-5-medium') == ('claude-opus-5-5', 'medium')
    assert g.claude_spec('claude-opus-5-5') == ('claude-opus-5-5', 'medium')
    assert g.claude_spec('claude-sonnet-5-5-high') == ('claude-sonnet-5-5', 'high')
    assert g.claude_spec('gemini-4-neon-high') is None
    assert g.claude_spec('cx/gpt-6.2-sol') is None


def test_models_legacy_keeps_history(monkeypatch):
    import rz
    monkeypatch.setitem(rz.CFG, 'models', {**rz.CFG['models'], 'gemini_high': 'claude-opus-5-5-medium',
                                           'gemini_med': 'claude-opus-5-5-medium', 'gemini_low': 'claude-opus-5-5-medium'})
    ok = rz.allowed_by('chapter:ch04')
    assert 'claude-opus-5-5-medium' in ok and 'gemini-4-neon-medium' in ok and 'gemini-4-neon-high' in ok
