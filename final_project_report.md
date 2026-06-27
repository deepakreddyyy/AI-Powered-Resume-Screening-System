# Final Project Report: AI-Powered Resume Screening & Candidate Ranking System

## 1. Introduction & Objectives
The goal of this project is to build an automated, AI-driven screening and ranking system that evaluates candidate resumes against a target job description. By leveraging Natural Language Processing (NLP) and vector space models, the system replaces manual resume screening with an objective, semantic, and feature-rich evaluation.

The system achieves the following key objectives:
* Extracts raw text from unstructured formats (PDF, DOCX, TXT).
* Preprocesses text by lowercasing, tokenizing, filtering stopwords/digits, and lemmatizing.
* Matches keywords against a customized taxonomy of technical, soft, and tool skills.
* Engineering features reflecting candidate education level, years of experience, and project involvement.
* Calculates semantic similarity utilizing TF-IDF Vectorization and Cosine Similarity.
* Aggregates features using a weighted ATS scoring model to produce a final candidate ranking.

---

## 2. System Architecture & High-Level Workflow
The system is constructed as a modular pipeline in Python:

```
                  +-----------------------------------+
                  |  Resumes (PDF, DOCX, TXT) / JDs   |
                  +-----------------+-----------------+
                                    |
                                    v
                  +-----------------+-----------------+
                  |          Text Extraction          |
                  |     (pypdf / pdfminer / docx)     |
                  +-----------------+-----------------+
                                    |
                                    v
                  +-----------------+-----------------+
                  |         NLP Preprocessing         |
                  |          (SpaCy / NLTK)           |
                  +-----------------+-----------------+
                                    |
                                    v
                  +-----------------+-----------------+
                  |      Information Extraction       |
                  |   (Names, Contact info, Skills)   |
                  +-----------------+-----------------+
                                    |
                                    v
                  +-----------------+-----------------+
                  |        Feature Engineering        |
                  |     (Education, Experience)       |
                  +--------+-----------------+--------+
                           |                 |
                           v                 v
            +--------------+---+     +-------+--------------+
            |  TF-IDF Mapping  |     |   Heuristic Scoring  |
            +--------------+---+     +-------+--------------+
                           |                 |
                           v                 v
            +--------------+-----------------+--------------+
            |  Similarity Score (Cosine) & Feature Merge    |
            +-----------------------+-----------------------+
                                    |
                                    v
            +-----------------------+-----------------------+
            |      Weighted Ranking & Heuristic Summary     |
            +-----------------------+-----------------------+
                                    |
                                    v
                  +-----------------+-----------------+
                  |      Output CSV & CLI Table       |
                  +-----------------------------------+
```

1. **Ingestion & Extraction**: Text is parsed using [resume_parser.py](file:///C:/Users/NIKHIL%20KUMAR/.gemini/antigravity/scratch/AI_Resume_Screening_Model/resume_parser.py) (routes to `pypdf`, `pdfminer`, or `docx` based on extensions).
2. **Preprocessing**: The text is cleaned and normalized in [preprocessing.py](file:///C:/Users/NIKHIL%20KUMAR/.gemini/antigravity/scratch/AI_Resume_Screening_Model/preprocessing.py) (Lemmatization using SpaCy's `en_core_web_sm` model, falling back to NLTK if unavailable).
3. **Information Extraction**: Classifies skills in [skill_extractor.py](file:///C:/Users/NIKHIL%20KUMAR/.gemini/antigravity/scratch/AI_Resume_Screening_Model/skill_extractor.py) and parses names and emails.
4. **Feature Engineering**: Calculates metrics in [feature_engineering.py](file:///C:/Users/NIKHIL%20KUMAR/.gemini/antigravity/scratch/AI_Resume_Screening_Model/feature_engineering.py).
5. **Similarity Evaluation**: Compares preprocessed text in [similarity.py](file:///C:/Users/NIKHIL%20KUMAR/.gemini/antigravity/scratch/AI_Resume_Screening_Model/similarity.py).
6. **Ranking & Summarization**: Combines metrics in [ranking.py](file:///C:/Users/NIKHIL%20KUMAR/.gemini/antigravity/scratch/AI_Resume_Screening_Model/ranking.py) and outputs a sorted Pandas DataFrame.

---

## 3. Technical Approach
* **NLP Pipeline**: Normalizes raw inputs by removing noise (formatting markers, non-standard punctuation, digits) while retaining technical abbreviations (e.g. `C++`, `C#`, `.NET`). Words are mapped to their base lemma representation to ensure "developing", "developer", and "developed" resolve to the same root word.
* **Skill Dictionary & Regular Expressions**: Implements a curated taxonomy of technical skills, frameworks, databases, tools, soft skills, and certifications. Custom word boundary regular expressions prevent false positives (e.g. matching "Go" as a programming language when used in normal text) while supporting characters like `+` and `#`.
* **Cosine Similarity via TF-IDF**: Resumes and the Job Description are converted into sparse vectors representing TF-IDF keyword weights. Cosine similarity calculates the cosine of the angle between the resume and JD vector, mapping semantic overlap to a 0–100 scale.
* **Weighted Multi-Criteria Evaluation**:
  $$\text{ATS Score} = (\text{Sim} \times 0.40) + (\text{Skill} \times 0.30) + (\text{Exp} \times 0.15) + (\text{Ed} \times 0.10) + (\text{Cert} \times 0.05)$$

---

## 4. System Limitations
* **Keyword Dependency**: TF-IDF models depend on lexical overlap. If a candidate uses synonyms of a skill (e.g., "Deep Neural Networks" instead of "Deep Learning"), cosine similarity may score them lower.
* **Layout Sensitivity**: Highly graphical resumes or multi-column PDF layouts can disrupt text flow during reading, leading to parsing failures.
* **Rule-based Feature Engineering**: Experience and education extraction rely on regular expressions and keyword structures which can misinterpret non-standard resumes (e.g. "I worked for 5 years before..." vs "5+ years of experience").

---

## 5. Future Improvements
* **Dense Semantic Embeddings**: Transition from lexical TF-IDF to transformer-based sentence embeddings (e.g., SBERT) to capture semantic synonyms out of the box.
* **Custom Named Entity Recognition (NER)**: Train a custom SpaCy NER pipeline on annotated resume data to classify specific entities like `JOB_TITLE`, `INSTITUTION`, and `SKILL`.
* **LLM Integration**: Deploy a local, lightweight Large Language Model (e.g., Llama-3-8B-Instruct via llama.cpp) to write highly customized candidate summaries and cover letters.
* **Recruiter Correction Loop**: Create a feedback loop allowing recruiters to manually correct experience/skill extraction errors, retraining the heuristics over time.
