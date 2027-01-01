# Set it up

Windows, RTX 3090, Muse Glimmer 1.5 30B Uncensored. Replace `C:\muse` with your own folder.

## 1. Files

| File | Size | Where |
|---|---:|---|
| Model for daily use, `Muse-Glimmer-1.5-30B-Unbound-INT4-Q4_K.gguf` | 16GB | [nokeepai on Hugging Face](https://huggingface.co/nokeepai/Muse-Glimmer-1.5-30B-Unbound-GGUF) |
| Uncensored model, `Muse-Glimmer-1.5-30B-Uncensored-Q4_K_M.gguf`, or `...-Q5_K_M.gguf` (20GB) for the best test score | 17GB | [AtomicChat on Hugging Face](https://huggingface.co/AtomicChat/Muse-Glimmer-1.5-30B-Uncensored-GGUF) |
| Draft model for turbo-win, `dflash-Muse-Glimmer-1.5-30B-INT4-Q4_K.gguf` | 1.9GB | [Meta on Hugging Face](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B-GGUF) |
| Draft model for llama.cpp, `dflash-Muse-Glimmer-1.5-30B-Q4_0.gguf` | 1.6GB | [AtomicChat on Hugging Face](https://huggingface.co/AtomicChat/Muse-Glimmer-1.5-30B-Uncensored-GGUF) |
| Picture reader, optional, `mmproj-Muse-Glimmer-1.5-30B-INT4.gguf` | 1.7GB | [Meta on Hugging Face](https://huggingface.co/meta-models/Muse-Glimmer-1.5-30B-GGUF) |

The picture reader of the Uncensored model is the same file as the one of the normal model, so the small INT4 version fits both.

## 2a. RTX 3090: turbo-win

Only for the RTX 3090. We tested version 0.7.4 on Windows.

1. Download the release of [glimmer-turbo-win](https://github.com/ApatheticMioz/glimmer-turbo-win) and compare its SHA-256 with the one in its README.
2. It needs the CUDA 13 runtime files. The [llama.cpp releases](https://github.com/ggml-org/llama.cpp/releases) offer them as `cudart-llama-bin-win-cuda-13.x-x64.zip`. Put the three DLL files next to `llama-server.exe`.
3. Its own `scripts\start.ps1` sets the speed options as environment variables. We used the same values, but one conversation at a time and these options. This is what we use every day:

```text
llama-server.exe -m C:\muse\Muse-Glimmer-1.5-30B-Unbound-INT4-Q4_K.gguf
  -c 262144 -np 1 -ngl 999 -fa on -b 2048 -ub 2048
  -ctk q8_0 -ctv q8_0 --cache-type-k-swa q8_0 --cache-type-v-swa q8_0
  --model-draft C:\muse\dflash-Muse-Glimmer-1.5-30B-INT4-Q4_K.gguf -ngld 999
  --spec-type draft-dflash --spec-draft-n-max 15 --prefill-batch-size 1024
  --jinja --chat-template-file config\glimmer-compat.jinja
  --host 127.0.0.1 --port 18085
```

Environment: `SPEC_TREE_N=32`, `LLAMA_ARG_CHAT_TEMPLATE_KWARGS={"reasoning_effort": "medium"}` (`xhigh` with Q4 or Q5), everything else as in `start.ps1`.

To let it read pictures add `--mmproj C:\muse\mmproj-Muse-Glimmer-1.5-30B-INT4.gguf --mmproj-vram-swap --image-max-tokens 1024`. Small text in full-screen captures may be read less well at 1024; that is not measured yet.

**For the setup with the best test score** use the Q5 file with `-c 196608` and close other programs that use the card: only about 0.3GB of graphics memory stays free. In one long session, Q5 at 192K with 4096-token pictures overflowed it and slowed everything down. If you use the PC while Q5 runs, take `-c 131072`. With Q5 at 192K and `--image-max-tokens 4096` a phone-sized screenshot took about 7 seconds, a desktop-sized one about 45 seconds.

**What did not work for us**

| Setting | Result |
|---|---|
| The llama.cpp draft file (Q4_0) in turbo-win | Stops while loading. Each program needs its own draft file |
| Conversation memory `f16` | Stops at the first request |
| Q4 model with memory `q4_1` | Very fast, but 1 of 2 reasoning answers was wrong and one text came back empty |

## 2b. Any other card, or the safe choice: llama.cpp

Use a current [llama.cpp](https://github.com/ggml-org/llama.cpp/releases). Our numbers are from build 13569.

```text
llama-server.exe -m C:\muse\Muse-Glimmer-1.5-30B-Uncensored-Q5_K_M.gguf
  -c 196608 -np 1 -ngl all -fa on -ub 512
  -ctk q8_0 -ctv q8_0
  --spec-type draft-dflash2 --spec-draft-model C:\muse\dflash-Muse-Glimmer-1.5-30B-Q4_0.gguf
  --spec-draft-n-max 15 --spec-draft-ngl all
  --jinja --host 127.0.0.1 --port 18085
```

- 24GB: Q5 with 192K. For 256K use `-c 262144`; only about 0.5GB stays free.
- Less than 24GB: we have no numbers to share yet. Start with a smaller file and a smaller context, and watch the free graphics memory. When it is full, reading gets several times slower.
- Pictures: `--mmproj` with the picture reader. On the CPU (`--no-mmproj-offload`) a desktop screenshot took about a minute, on the card 11 seconds.

## 3. Power

`nvidia-smi -pl 250` (as administrator). The limit is gone after a restart, so set it again each time or with a task at logon, and check it with `nvidia-smi --query-gpu=power.limit --format=csv`.

Without a draft model, 280W made writing 26% and reading 8% faster than 250W, but the highest temperature rose from 74°C to 86°C, and at 280W our card stopped answering twice in one evening. Details: [power-and-hardware.md](power-and-hardware.md#the-card-stopped-answering-at-280w)

## 4. Coding tool

Any tool that speaks the OpenAI API works: base URL `http://127.0.0.1:18085/v1`. We used omp. Set in the tool:

| Setting | Value |
|---|---|
| Context | 262144 with Q4. With Q5: the value after `-c` |
| Longest answer | 32768. With 16384 long answers were cut off |
| Shorten the conversation at | about 222000 tokens with 256K, 165000 with 192K. In omp write `f222000`: a plain `222000` is lowered by another 15%, to about 188700 |
| Thinking effort | `medium` with INT4-Q4_K, `xhigh` with Q4_K_M and Q5 |
