# Mini Virus Hunter: neural networks from first principles

Two small, dependency-free Python programs that show how a neural network learns, using a toy "is this program malicious?" problem. They were written as the learning step before [Bekçi](https://github.com/oguz-ozturk9241/bekci), a real local security assistant.

| Program | What it shows |
|---|---|
| [`mini_virus_avcisi.py`](mini_virus_avcisi.py) | A **single neuron** (logistic regression) trained with gradient descent on 5 behavioral features, such as file changes, encryption activity and unknown connections. A hidden "teacher" rule generates the labels, with 5% deliberate label noise, and the program compares the learned weights with the hidden ones. |
| [`iki_katmanli_avci.py`](iki_katmanli_avci.py) | A **two-layer network** solving a rule that a single neuron cannot learn, showing why hidden layers matter. |

Both programs only do arithmetic. They do not touch the internet, files or other programs; every "program" they classify is a synthetic sample.

## Run

```powershell
python mini_virus_avcisi.py
python iki_katmanli_avci.py
```

Python 3.8+ and the standard library are all you need. The output is in Turkish.

## License

[MIT](LICENSE)
