# How the search demo finds evidence

## Finding a match

A question about an exact error identifier benefits from keyword matching. A question that paraphrases the handbook can benefit from vector search. The demo runs both searches and combines their ranked lists. A passage that ranks highly in both lists receives more weight. Each search can use a different scoring scale because the combination uses position.

## Checking relevance

A reranker reads the question and each candidate passage together. It can move a better match ahead of a passage that happens to share more words with the question. The demo compares the best score to a threshold before asking a language model to write an answer. If the best score is too low, the demo reports insufficient evidence.

## Checking quotes

A cited quote must appear in a selected passage. The demo checks the passage against the current source before generation and checks it again before returning a citation. A change to the source can invalidate a citation until the index is rebuilt.

## Limits of a citation

An exact quote can still leave out an exception. A response time might depend on a support plan described in another section. Checking a quote alone cannot establish that the answer included every relevant condition.
