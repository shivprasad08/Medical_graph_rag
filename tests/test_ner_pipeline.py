import pytest
from src.nlp.ner_pipeline import MedicalNER

@pytest.fixture(scope="module")
def ner():
    return MedicalNER()

def test_extract_drug_names(ner):
    text = "Metformin is a common medication."
    entities = ner.extract(text)
    drug_names = [e["name"].lower() for e in entities["drugs"]]
    assert "metformin" in drug_names

def test_extract_disease_names(ner):
    text = "The patient was diagnosed with Type 2 Diabetes."
    entities = ner.extract(text)
    disease_names = [e["name"].lower() for e in entities["diseases"]]
    assert any("diabetes" in d for d in disease_names)

def test_empty_text(ner):
    entities = ner.extract("")
    assert all(len(v) == 0 for v in entities.values())

def test_batch_extraction(ner):
    texts = ["Metformin for diabetes.", "Aspirin for heart pain."]
    results = ner.extract_batch(texts)
    assert len(results) == 2
    assert any("metformin" in e["name"].lower() for e in results[0]["drugs"])
    assert any("aspirin" in e["name"].lower() for e in results[1]["drugs"])
