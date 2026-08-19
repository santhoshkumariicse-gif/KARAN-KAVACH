import pytest
from core.discovery.corpus.manager import CorpusManager, CorpusEntry

def test_corpus_deduplication():
    manager = CorpusManager()
    
    # Same hash due to same raw data
    entry1 = CorpusEntry(input_id="1", source="Fuzz", data_format="json", raw_data=b"test")
    entry2 = CorpusEntry(input_id="2", source="Fuzz", data_format="json", raw_data=b"test")
    
    assert manager.add_input(entry1) is True
    assert manager.add_input(entry2) is False
    assert len(manager.corpus) == 1

def test_corpus_minimization():
    manager = CorpusManager()
    
    entry1 = CorpusEntry(input_id="1", source="Fuzz", data_format="json", raw_data=b"A", coverage_score=0.1)
    entry2 = CorpusEntry(input_id="2", source="Fuzz", data_format="json", raw_data=b"B", coverage_score=0.9)
    entry3 = CorpusEntry(input_id="3", source="Fuzz", data_format="json", raw_data=b"C", crash_status=True)
    
    manager.add_input(entry1)
    manager.add_input(entry2)
    manager.add_input(entry3)
    
    minimized = manager.minimize_corpus()
    # entry1 should be discarded because coverage < 0.5 and no crash
    assert len(minimized) == 2
    hashes = [e.hash for e in minimized]
    assert entry2.hash in hashes
    assert entry3.hash in hashes
