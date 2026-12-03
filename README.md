**English** | [Русский](README.ru.md)

# Triplet Model: Knowledge Graph for Information Security Regulations

Bachelor's thesis project (Ural Federal University, 2025).

The project builds a knowledge graph from Russian-language information security texts (laws, regulations, guidelines). An LLM (YandexGPT) extracts *subject – predicate – object – description* triplets from raw text; the triplets are cleaned, normalized and semantically filtered, then stored in Neo4j. A command-line interface lets an ontologist add, review and update triplets and query the graph.

## How it works

```
text ──► YandexGPT ──► raw triplets ──► post-processing ──► semantic aggregation ──► Neo4j
                       (JSON)           (cleaning,          (entity merging,          (graph)
                                         morphology)         topic & cluster filter)
```

1. **Extraction.** A few-shot prompt asks YandexGPT Lite to return triplets as JSON: active-voice verbs as predicates, short noun phrases in the nominative case as subjects and objects, with lists split into separate triplets. Only triplets related to information security are kept.
2. **Post-processing** (`graph_builder/postprocessing.py`). Validation and text cleaning; with `pymorphy2`, verbs and prepositions that leaked into the object move to the predicate, and entities are converted to the nominative case.
3. **Semantic aggregation** (`graph_builder/graph_preprocessing.py`), using sentence embeddings from a Russian BERT model:
   - entities with cosine similarity ≥ 0.75 are merged under their most frequent name;
   - triplets far from the topic "information security" (similarity < 0.4) are dropped;
   - triplets are clustered (UMAP + HDBSCAN), and noise points are removed;
   - only connected components with at least 8 nodes are kept.
4. **Loading** (`graph_builder/neo4j_loader.py`). Entities become `:Entity` nodes; predicates become relationship types, and descriptions are stored as relationship properties.

## Features

- Triplet extraction from free text with YandexGPT
- A buffer of candidate triplets (`graph_actions/triplet_buffer.jsonl`) that is reviewed before it is written to the graph
- Manual triplet entry with a similarity check against the existing graph: add, replace or delete similar triplets
- Graph update from the buffer, with near-duplicate (similarity ≥ 0.85) older relations replaced
- Queries, all matching the user's input to graph nodes by meaning rather than exact string:
  - all relations of an entity
  - the triplets most similar to a given triplet
  - the shortest path (up to 6 hops) between two entities

## Tech stack

Python · YandexGPT API · sentence-transformers · pymorphy2 · UMAP · HDBSCAN · NetworkX · Neo4j

## Usage

**Build a graph from a text** (full pipeline, including post-processing and filtering):

```bash
python dev_test.py
```

**Interactive CLI** for the ontologist and for queries:

```bash
python main.py
```

```
=== Main menu ===
1. Ontologist mode
   a) Update the graph from the buffer
   b) Add a single triplet manually
   c) Upload a text and extract triplets
2. Find all relations of an entity
3. Find similar triplets
4. Find an indirect relation (path) between two entities
0. Exit
```

The CLI itself is in Russian.

## Project structure

```
├── main.py                        # CLI entry point
├── dev_test.py                    # full text → graph pipeline
├── parser.py                      # helper script that collected regulation texts (consultant.ru)
├── access.json                    # YandexGPT credentials (template)
├── requirements.txt
├── graph_actions/
│   ├── buffer.py                  # triplet buffer (JSONL)
│   ├── graph_update.py            # buffer → graph, replacing outdated relations
│   ├── manual_triplet.py          # manual triplet entry
│   ├── text_upload.py             # text → triplets → buffer
│   ├── object_query.py            # relations of an entity
│   ├── relation_similarity.py     # similar triplets search
│   └── relation_path.py           # shortest path between entities
└── graph_builder/
    ├── yandex_gpt_integration.py  # prompt and YandexGPT API calls
    ├── postprocessing.py          # cleaning and morphological normalization
    ├── graph_preprocessing.py     # entity merging, topic and cluster filtering
    ├── embeddings_utils.py        # shared embedding model
    └── neo4j_loader.py            # writing triplets to Neo4j
```

## Limitations

- The prompt, the morphology rules and the embedding model are specific to Russian.
- The thresholds (0.75, 0.4, 0.85, 8 nodes) were tuned empirically on test examples from the thesis corpus and may need adjustment for other texts.
- The similarity search loads every triplet from the graph into memory, so it suits small and medium graphs.
# Triplet Model for IS\_Ontology

Проект представляет собой интерактивную систему для извлечения, обработки и визуализации триплетов (субъект-предикат-объект-описание). Система позволяет формировать граф знаний, осуществлять поиск связей между объектами, а также управлять онтологией через пользовательский CLI-интерфейс.

---

## Функциональность

* Извлечение триплетов из текста с помощью модели YandexGPT
* Очистка, нормализация и семантическая агрегация триплетов
* Буферизация и ручное управление добавлением/обновлением/удалением триплетов
* Обновление графа знаний в Neo4j с удалением устаревших связей
* Поиск:

  * всех связей у объекта
  * похожих связей по введённому триплету
  * прямых и непрямых связей между двумя объектами

---

## Установка и запуск

### Зависимости

```bash
pip install -r requirements.txt
```

### Конфигурация

Создайте файл `access.json` с параметрами доступа к YandexGPT:

```json
{
  "OAUTH_TOKEN": "<ваш токен>",
  "FOLDER_ID": "<ваш folder_id>"
}
```

### Запуск CLI-интерфейса

```bash
python main.py
```

---

## Структура проекта

```
project_root/
├── main.py                        # CLI-интерфейс пользователя
├── dev_test.py                    # Тестовая отладка пайплайна
├── access.json                    # Токены доступа к Yandex API
├── requirements.txt               # Зависимости проекта
├── graph_actions/
│   ├── buffer.py                  # Работа с буфером триплетов
│   ├── triplet_buffer.jsonl       # Файл с буфером триплетов
│   ├── graph_update.py            # Обновление графа с учётом новых триплетов
│   ├── manual_triplet.py          # Добавление триплета вручную
│   ├── text_upload.py             # Обработка текста с извлечением триплетов
│   ├── object_query.py            # Поиск всех связей у объекта
│   ├── relation_similarity.py     # Поиск похожих триплетов
│   └── relation_path.py           # Поиск прямых/непрямых связей между объектами
├── graph_builder/
│   ├── postprocessing.py          # Очистка и нормализация триплетов
│   ├── graph_preprocessing.py     # Семантическая агрегация и фильтрация
│   ├── neo4j_loader.py            # Загрузка триплетов в Neo4j
│   ├── embeddings_utils.py        # Модель эмбеддингов и утилиты
│   └── yandex_gpt_integration.py  # Вызов LLM YandexGPT

```

---

## Пример использования

```bash
$ python main.py
=== Меню системы ===
1. Режим онтолога
2. Найти связи у объекта
3. Найти похожие связи у двух объектов
4. Найти непрямую связь между двумя объектами
0. Выход

> 1
--- Режим онтолога ---
a) Обновить граф
b) Загрузить триплет вручную
c) Загрузить текст и извлечь триплеты
x) Назад
```

---
