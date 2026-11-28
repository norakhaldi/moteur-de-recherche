# Information Retrieval System – TF-IDF

A web-based Information Retrieval System developed using Python and Flask.

## Overview

This project implements a document indexing and retrieval system based on the TF-IDF weighting model. It allows users to upload text documents, build an index, and search for relevant documents.

## Features

- Upload multiple `.txt` documents.
- Text preprocessing: normalization, stop-word removal, and stemming.
- Manual TF-IDF computation.
- Index visualization.
- Document search using:
  - Cosine Similarity
  - Euclidean Distance
- Ranked search results.

## Technologies

- Python
- Flask
- HTML / CSS
- TF-IDF
- Git / GitHub

## Installation

```bash
git clone https://github.com/TON_USERNAME/TP_RI.git
cd TP_RI
pip install -r requirements.txt
```

## Run the application

```bash
python -m flask --app app run --debug
```

Open `http://127.0.0.1:5000` in your browser.

## Academic Project

Developed as part of the Information Retrieval course.
