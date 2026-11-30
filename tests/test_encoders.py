import numpy as np
import pytest

from setu.encoders import masked_mean, retrieval_texts


def test_padding_does_not_change_pooled_embedding():
    hidden = np.array([[[2., 4.], [4., 2.], [900., 900.]]])
    assert np.allclose(masked_mean(hidden, np.array([[1, 1, 0]])), [[3, 3]])
    with pytest.raises(ValueError):
        masked_mean(hidden, np.array([[0, 0, 0]]))


def test_model_specific_prompts_apply_to_hindi_and_english():
    assert retrieval_texts(["हिन्दी"], "e5", "query") == ["query: हिन्दी"]
    assert retrieval_texts(["refund"], "nandi", "document") == [
        "title: none | text: refund"]


def test_adapter_uses_its_base_models_retrieval_prompt():
    assert retrieval_texts(["रिफंड"], "adapted", "query") == ["query: रिफंड"]
