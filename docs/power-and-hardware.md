# Power, heat and the test PC

## The PC

| Part | |
|---|---|
| Graphics card | NVIDIA RTX 3090 24GB, Gigabyte, PCIe 3.0 x16 |
| Processor | AMD Ryzen 7 5800X3D |
| Board | ASUS TUF B450M-PRO GAMING |
| Memory | 24GB DDR4 (3 x 8GB) at 2133 MT/s |
| Disk | NVMe SSD |
| Power supply | 850W |
| System | Windows 11 Home, NVIDIA driver 610.88 |
| Monitor | On the same card, so a part of its memory is always in use |

Slow system memory matters for one thing: reading pictures on the processor.

## How many watts?

We use **250W** every day. The speed and coding tests on this site ran at 280W. Q5, 256K, no draft model, a text of 85,000 tokens:

| | 250W | 280W | Change |
|---|---:|---:|---:|
| Writing | 22.3 tok/s | 28.1 tok/s | **+26%** |
| Reading | 894 tok/s | 963 tok/s | +8% |
| Total time | 163 s | 142 s | -13% |
| Highest temperature | 74°C | 86°C | +12°C |
| Average fan | 75% | 93% | |

## The card stopped answering at 280W

On the evening of 27 December the graphics driver lost the card twice. The screen went dark and only a restart helped. The setup was turbo-win, Q4, 256K, 280W.

| Time | What happened just before | Windows log |
|---|---|---|
| 21:19 | 84°C, the card slowed itself down because of heat | 2 seconds later: `nvlddmkm` 153, "UCodeReset TDR" |
| 22:47 | 87°C, a conversation had just been shortened and was read again | 5 seconds later: the same error |

In the second case the card went from 60 to 87°C in about 25 seconds. The fan reached 100% only at the end.

The same evening it also reached 82 to 86°C several times at 280W and kept running. So the heat is the likely reason, not a proven one. The power supply and its cables are still open.

At 250W the same kind of work ran for about three hours, with rereads of up to 217,000 tokens, without a failure. The highest temperature we noted was 82°C. Numbers: [results/daily_use.json](../results/daily_use.json)

## Quiet: which watts with which fan?

The question was: which is the weakest fan that holds the temperature while the model writes without a break? Each step ran 15 minutes or longer, or until the GPU reached 82°C or its memory 100°C. No draft model.

| Watts | Fan | Fan RPM | GPU | Hot spot | Memory | Writing | Result |
|---|---|---|---|---|---|---|---|
| 200 | 60% | 1370 / 1132 | 68°C | 79°C | 88°C | 16.0 tok/s | **holds** |
| 220 | 70% | 1829 / 1508 | 61°C | 73°C | 86°C | 20.7 tok/s | **holds** |
| 250 | 70% | 1829 / 1507 | 82°C | 93°C | 96°C | 25.3 tok/s | too hot, stopped |
| 200 | 50% | 914 / 753 | 82°C | 93°C | 90°C | 15.5 tok/s | too hot, stopped |

**Best quiet settings: 200W with the fan at 60%, or 220W with the fan at 70%.** At 250W even 70% was not enough. The automatic fan settled near 74%.

First round, shorter steps:

| Watts | Fan | Seconds | GPU | Memory | Writing | Result |
|---|---|---|---|---|---|---|
| 250 | 70% | 369 | 82°C | 94°C | 25.8 tok/s | too hot |
| 220 | 70% | 180 | 61°C | 86°C | 20.8 tok/s | holds |
| 220 | 60% | 279 | 82°C | 92°C | 19.1 tok/s | too hot |
| 200 | 70% | 180 | 58°C | 82°C | 16.9 tok/s | holds |
| 200 | 60% | 369 | 67°C | 88°C | 16.1 tok/s | holds |
| 200 | 50% | 102 | 82°C | 90°C | 14.6 tok/s | too hot |

How it sounds: we had no sound meter. The owner of the PC sits next to it and found 250W and 280W less annoying than expected. The fan ran at 60, 70, 74 and 82% on average at 200, 220, 250 and 280W.

## Loud: does more than 280W help?

Hardly. Short runs with the original model as Q5_K_L, one and two conversations at once:

| Watts | One | Two, each | Two together | Peak GPU |
|---|---|---|---|---|
| 420 | 36.8 tok/s | 33.6, 35.0 | 47.1 tok/s | 83°C |
| 350 | 33.8 tok/s | 31.1 to 32.9 | 43.8 tok/s | 85°C |
| 320 | 35.1 tok/s | 31.5, 32.9 | 44.1 tok/s | 60°C |
| 280 | 33.5 tok/s | 29.0, 30.2 | 39.8 tok/s | 58°C |

From 280W to 420W one conversation gained 10%, for half more power. Temperatures are only a rough guide, because the card was not equally warm at the start.

**The PC switched off once at 320W.** The last reading was 85°C, Windows logged only a sudden loss of power. Two of the three power plugs of the card shared one cable. We cannot prove that this was the reason, but use a separate cable for every plug.

## A whole night

[results/hardware_every_5s.csv](../results/hardware_every_5s.csv) holds power, temperature, fan, graphics memory and RAM every five seconds for seven hours of tests. The card used 22 to 23.5GB of its 24GB. System RAM peaked at 23.5GB with all other programs on the PC.

Every temperature, by watts, fan, setup and kind of work, with charts: [open the interactive page](https://cassiiopeia.github.io/muse-glimmer-1.5-rtx3090-benchmark/#heat)
