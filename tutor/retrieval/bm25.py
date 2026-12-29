"""Task 2: keyword search, built from scratch.

Level 1: tokenize + overlap_score  -> "how many question words appear in this chunk?"
Level 2: BM25                      -> the three common-sense rules, as a formula
Level 3: BM25 with a fast matrix version + tuning k1 and b (see task2 Level 3)
"""
from __future__ import annotations

import math
import re
import collections
from collections import Counter

import numpy as np

STOPWORDS = {
    "a", "an", "the", "is", "are", "was", "were", "be", "been", "of", "to", "in", "on", "for",
    "and", "or", "it", "this", "that", "with", "as", "by", "at", "from", "we", "you", "i",
    "how", "what", "why", "when", "which", "do", "does", "can", "if", "then", "so", "its",
    "there", "their", "these", "those", "will", "would", "should", "into", "than", "not", "but",
    "me", "my", "our", "us", "use", "using",
}


# ----------------------------------------------------------------------------
# Level 1
# ----------------------------------------------------------------------------
def tokenize(text: str) -> list[str]:
    """Turn text into a list of lowercase word tokens.

    - lowercase everything
    - a token is a run of letters/digits (regex [a-z0-9]+); everything else separates tokens
    - drop tokens that are in STOPWORDS
    tokenize("What is the Fenwick tree? O(log n)!") -> ["fenwick", "tree", "o", "log", "n"]
    """
    text=text.lower()
    words=re.findall(r"[a-z0-9]+",text)
    words=[x for x in words if x not in STOPWORDS]
    return words
    
    # TODO (Task 2, Level 1)
    # Hint: re.findall(r"[a-z0-9]+", text.lower()) gives you the words. Then filter out STOPWORDS.
   


def overlap_score(query_tokens: list[str], doc_tokens: list[str]) -> int:
    """The simplest possible search score: how many DISTINCT query words appear in the doc."""
    
    
    distinct=set(doc_tokens)
    c=0
    for i in distinct:
        if i in query_tokens:
            c+=1
    return c
        
    # TODO (Task 2, Level 1)   Hint: Python sets.
    
   
 
   


# ----------------------------------------------------------------------------
# Level 2
# ----------------------------------------------------------------------------
class BM25:
    """BM25 scoring over a list of tokenized documents.

    For a query q and a document d:
        score(q, d) = sum over each query token t of   idf(t) * tf_part(t, d)

        idf(t)      = ln(1 + (N - df(t) + 0.5) / (df(t) + 0.5))       # rule 1: rare words matter more
        tf_part     = tf * (k1 + 1) / (tf + k1 * (1 - b + b * len(d) / avgdl))
                      # rule 2: repeats help, but less and less  (controlled by k1)
                      # rule 3: long documents don't win just by being long (controlled by b)
    where
        N      = number of documents
        df(t)  = number of documents containing t at least once
        tf     = how many times t occurs in d
        avgdl  = average document length (in tokens)
    A query token that appears twice in the query counts twice.
    """

    def __init__(self, k1: float = 1.5, b: float = 0.75):
        self.k1 = k1
        self.b = b

    def fit(self, docs_tokens: list[list[str]]) -> "BM25":
        """Precompute everything that does not depend on the query."""
        # TODO (Task 2, Level 2) Compute and store on self:
        #   self.N         number of documents
        self.N= len(docs_tokens)
        #   self.doc_lens  numpy array with the length (in tokens) of every document
        self.doc_lens= np.array([len(i) for i in docs_tokens])
        #   self.avgdl     average document length
        self.avgdl= self.doc_lens.sum()/self.N
        #   self.tfs       list of Counter objects, one per document (collections.Counter(tokens))
        self.tfs= [collections.Counter(i) for i in docs_tokens]
        #   self.df        dict: token -> number of documents containing it (count each doc once!)
        self.df={}
        for tf in self.tfs:
            for word in tf:
                self.df[word]= self.df.get(word, 0) + 1
        #  self.idf       dict: token -> self._idf(df)
        self.idf={}
        for key, value in self.df.items():
            self.idf[key]= self._idf(value)
        # then `return self` so you can write BM25().fit(docs).
        return self
        

    def _idf(self, df: int) -> float:
        # TODO (Task 2, Level 2): rule 1, the idf formula from the class docstring. Use math.log.
        return math.log(1 + (self.N - df + 0.5) / (df + 0.5))

    def score(self, query_tokens: list[str]) -> np.ndarray:
        """Return an array of length N with the BM25 score of every document."""
        # TODO (Task 2, Level 2)
        scores = np.zeros(self.N)
        # (skip tokens with no idf, they appear in no document)
        for t in query_tokens:
            if t not in self.idf:
                continue
            else:
                s=0
                for i in self.tfs:
                    tf=i[t]
                    k1=self.k1
                    b=self.b
                    scores[s]+= self.idf[t]*tf*(k1+1)/(tf + k1*(1-b+b*self.doc_lens[s]/self.avgdl))
                    s+=1
        return scores
                
            
        #     for every document i: add  idf(t) * tf * (k1 + 1) / (tf + k1 * (1 - b + b * len_i / avgdl))
        # Start with plain Python loops. Level 3 asks you to make it faster with numpy.
        

    def top_k(self, query_tokens: list[str], k: int = 5) -> list[tuple[int, float]]:
        """Indices and scores of the k best documents, best first (ties: lower index first)."""
        scores= self.score(query_tokens)
        a=np.sort(scores)
        b=np.argsort(-scores, kind="stable")[:k]
        result=[]
        for i, s in zip(b, a[::-1]):
            result.append((int(i),float(s)))
        return result
            
        # Hint: scores = self.score(query_tokens); sort the indices by score, highest first;
        #       for equal scores the smaller index comes first.
        


# ----------------------------------------------------------------------------
# Wrapper used by the rest of the project (given)
# ----------------------------------------------------------------------------
class BM25Retriever:
    name = "bm25"

    def __init__(self, chunks, k1: float = 1.5, b: float = 0.75):
        self.chunks = chunks
        self.bm25 = BM25(k1, b).fit([tokenize(c.index_text()) for c in chunks])

    def search(self, query: str, k: int = 5):
        """Return [(chunk, score), ...] best first."""
        return [(self.chunks[i], s) for i, s in self.bm25.top_k(tokenize(query), k)]
