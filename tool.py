"""
Keyword extractor tool for business/news/text analysis.

This module defines a lightweight `Tool` wrapper and a heuristic-based
keyword extraction function suitable for use by AI agents. The extractor
relies only on the Python standard library.
"""

from __future__ import annotations

from collections import Counter
import re
from typing import Any, Callable, Dict, List, Optional, Tuple


class Tool:
    """
    Generic callable wrapper representing a tool usable by an AI agent.

    Parameters
    ----------
    name:
        Unique name of the tool.
    description:
        Human-readable description of what the tool does.
    fn:
        Underlying callable to invoke when `execute` is called.
    """

    def __init__(self, name: str, description: str, fn: Callable[..., Dict[str, Any]]) -> None:
        self.name: str = name
        self.description: str = description
        self.fn: Callable[..., Dict[str, Any]] = fn

    def execute(self, **kwargs: Any) -> Dict[str, Any]:
        """
        Execute the underlying tool function with the provided keyword arguments.

        Parameters
        ----------
        **kwargs:
            Arbitrary keyword arguments passed to the underlying callable.

        Returns
        -------
        dict
            A JSON-serializable dictionary result returned by the underlying
            callable. The shape is defined by the wrapped function.
        """
        return self.fn(**kwargs)


# Basic English stopword list (not exhaustive, but sufficient for heuristic use).
_ENGLISH_STOPWORDS: Tuple[str, ...] = (
    "a",
    "an",
    "and",
    "are",
    "as",
    "at",
    "be",
    "but",
    "by",
    "for",
    "from",
    "has",
    "have",
    "he",
    "in",
    "is",
    "it",
    "its",
    "of",
    "on",
    "or",
    "that",
    "the",
    "their",
    "there",
    "they",
    "this",
    "to",
    "was",
    "were",
    "will",
    "with",
    "we",
    "you",
    "your",
    "our",
    "us",
)

_STOPWORD_SET = frozenset(_ENGLISH_STOPWORDS)


def _build_error_response(error: Exception | str) -> Dict[str, Any]:
    """
    Construct a standardized JSON-serializable error response.

    Parameters
    ----------
    error:
        The error instance or message describing what went wrong.

    Returns
    -------
    dict
        Dictionary with `success`, `error`, and `data` fields.
    """
    if isinstance(error, Exception):
        error_type = type(error).__name__
        message = str(error) or repr(error)
    else:
        error_type = "Error"
        message = str(error)

    return {
        "success": False,
        "error": {
            "type": error_type,
            "message": message,
        },
        "data": None,
    }


def _tokenize(text: str) -> List[str]:
    """
    Tokenize input text into lowercase word tokens using a simple heuristic.

    Parameters
    ----------
    text:
        Input text from which tokens should be extracted.

    Returns
    -------
    list of str
        List of lowercase word tokens containing only alphabetic characters
        and apostrophes.
    """
    # Match alphabetic sequences and apostrophes (e.g., "company's").
    tokens = re.findall(r"[A-Za-z']+", text.lower())
    return tokens


def _generate_phrases(tokens: List[str], phrase_length: int) -> List[str]:
    """
    Generate contiguous phrases (n-grams) from tokens while filtering stopwords.

    Parameters
    ----------
    tokens:
        List of word tokens.
    phrase_length:
        Length of each phrase in words. Must be a positive integer.

    Returns
    -------
    list of str
        List of candidate keyword phrases as strings.
    """
    if phrase_length <= 0:
        raise ValueError("phrase_length must be a positive integer.")

    if not tokens:
        return []

    phrases: List[str] = []

    if phrase_length == 1:
        # Single-word keywords: exclude pure stopwords.
        for token in tokens:
            if token not in _STOPWORD_SET:
                phrases.append(token)
        return phrases

    # Multi-word phrases: build n-grams and discard those that are entirely stopwords.
    for i in range(len(tokens) - phrase_length + 1):
        window = tokens[i : i + phrase_length]
        if all(t in _STOPWORD_SET for t in window):
            continue
        phrase = " ".join(window)
        phrases.append(phrase)

    return phrases


def _validate_inputs(text: str, phrase_length: int, top_n: int) -> None:
    """
    Validate input parameters for keyword extraction.

    Parameters
    ----------
    text:
        Input text to analyze.
    phrase_length:
        Desired phrase length in words. Must be a positive integer.
    top_n:
        Number of top phrases to return. Must be a positive integer.

    Raises
    ------
    ValueError
        If any of the parameters fails validation.
    """
    if not isinstance(text, str):
        raise ValueError("`text` must be a string.")

    stripped = text.strip()
    if not stripped:
        raise ValueError("`text` must be a non-empty string.")

    if not isinstance(phrase_length, int) or phrase_length <= 0:
        raise ValueError("`phrase_length` must be a positive integer.")

    if not isinstance(top_n, int) or top_n <= 0:
        raise ValueError("`top_n` must be a positive integer.")


def extract_keywords(
    text: str,
    phrase_length: int = 1,
    top_n: int = 10,
) -> Dict[str, Any]:
    """
    Extract top keyword phrases from text using simple frequency heuristics.

    The algorithm performs the following steps:

    1. Validate input parameters.
    2. Tokenize text into word tokens.
    3. Generate contiguous phrases of the requested length (n-grams),
       filtering phrases composed entirely of stopwords.
    4. Rank phrases by frequency and return the top N.

    Parameters
    ----------
    text:
        Input text to analyze.
    phrase_length:
        Desired phrase length in words. Typical values are 1, 2, or 3.
    top_n:
        Maximum number of top keyword phrases to return. Defaults to 10.

    Returns
    -------
    dict
        JSON-serializable dictionary with the following structure:

        - success (bool): Indicates whether extraction succeeded.
        - error (dict or None): Error information when `success` is False.
        - data (dict or None): On success, contains:
            - keywords (list of dict): Each with:
                - phrase (str): The keyword phrase.
                - count (int): Frequency of the phrase.
            - metadata (dict): Additional information, including:
                - text_length (int): Length of the input text in characters.
                - token_count (int): Number of tokens after tokenization.
                - phrase_length (int): Phrase length used.
                - top_n (int): Top N limit used.
                - stopword_filtered (bool): Whether stopword filtering was applied.
    """
    try:
        _validate_inputs(text=text, phrase_length=phrase_length, top_n=top_n)

        tokens = _tokenize(text)
        phrases = _generate_phrases(tokens, phrase_length)

        if not phrases:
            # No candidate phrases; still considered a successful call.
            return {
                "success": True,
                "error": None,
                "data": {
                    "keywords": [],
                    "metadata": {
                        "text_length": len(text),
                        "token_count": len(tokens),
                        "phrase_length": phrase_length,
                        "top_n": top_n,
                        "stopword_filtered": True,
                    },
                },
            }

        counter = Counter(phrases)
        most_common: List[Tuple[str, int]] = counter.most_common(top_n)

        keywords_payload = [
            {"phrase": phrase, "count": count} for phrase, count in most_common
        ]

        return {
            "success": True,
            "error": None,
            "data": {
                "keywords": keywords_payload,
                "metadata": {
                    "text_length": len(text),
                    "token_count": len(tokens),
                    "phrase_length": phrase_length,
                    "top_n": top_n,
                    "stopword_filtered": True,
                },
            },
        }
    except Exception as exc:  # noqa: BLE001
        # Catch all errors to ensure a JSON-serializable response.
        return _build_error_response(exc)


def _keyword_extractor_tool_fn(
    text: str,
    phrase_length: int = 1,
    top_n: int = 10,
) -> Dict[str, Any]:
    """
    Wrapper function to adapt `extract_keywords` for use with the `Tool` class.

    Parameters
    ----------
    text:
        Input text to analyze.
    phrase_length:
        Desired phrase length in words.
    top_n:
        Maximum number of top keyword phrases to return.

    Returns
    -------
    dict
        The JSON-serializable result of `extract_keywords`, containing
        `success`, `error`, and `data` fields.
    """
    return extract_keywords(text=text, phrase_length=phrase_length, top_n=top_n)


keyword_extractor_tool: Tool = Tool(
    name="keyword_extractor",
    description=(
        "Heuristic keyword and key-phrase extractor for business, "
        "news, and general text analysis. Supports stopword filtering, "
        "configurable phrase length, and top-N selection."
    ),
    fn=_keyword_extractor_tool_fn,
)
