# The optional trained model

The demo sorts messages with rules by default. This folder trains a small model that can take over that one step. The checks that send legal, injury, very large, unreadable and "don't cancel" messages to a person still run first, and a person still approves every reply.

## How it was trained

* The base is XLM RoBERTa (`FacebookAI/xlm-roberta-base`), fine tuned on one RTX 3060. Three runs took about nine minutes, including the model download.
* It learned from 4,200 made up messages, built from the patterns in `phrases.py` with random items, cities and spelling mistakes. No real customer messages were used.
* A separate set of 70 messages was written and saved before the training data. It was only used for the final score.
* The run to keep and the cutoff for asking a person were chosen on other messages, not on those 70.

## Results on the 70 locked messages

| Version | Right | Wrong pile | Sent to a person without need |
| --- | --- | --- | --- |
| Rules | 26 | 3 | 41 |
| Simple character model | 39 | 16 | 15 |
| Trained model, run 1 | 45 | 7 | 18 |
| Trained model, run 2 (kept) | 49 | 8 | 13 |
| Trained model, run 3 | 49 | 15 | 6 |

The model gets far more right, but it also puts more messages in a wrong pile, 8 against 3. On the 24 sample messages it matches 22. The two misses are complaints that it left for a person.

All of these messages were made up by the same author, so this is not a measure of real world accuracy.

## Train and run it

You need an NVIDIA GPU and a CUDA build of PyTorch. The trained files are about 570 MB and are not in this repo.

```
pip install torch transformers sentencepiece protobuf safetensors
python3 model/train.py
python3 run_with_model.py
```
