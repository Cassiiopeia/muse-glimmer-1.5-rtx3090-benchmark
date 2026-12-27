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

We use **280W**. Q5, 256K, no draft model, a text of 85,000 tokens:

| | 250W | 280W | Change |
|---|---:|---:|---:|
| Writing | 22.3 tok/s | 28.1 tok/s | **+26%** |
| Reading | 894 tok/s | 963 tok/s | +8% |
| Total time | 163 s | 142 s | -13% |
| Highest temperature | 74°C | 86°C | +12°C |
| Average fan | 75% | 93% | |

Short earlier tests on other days, one or two runs each, so only a rough guide:

| Limit | Writing |
|---:|---:|
| 220W | 21.3 tok/s |
| 250W | 27.2 tok/s |
| 280W | 30 to 33 tok/s |
| 300W | 31.5 to 33.1 tok/s, up to 83°C |

- Above 280W we saw no real gain. The PC switched off once at 320W. We do not know why, so we stay below.
- Below 250W the card is quiet but clearly slower.
- While writing, the card stays near 74°C. Long texts heat it most.

## A whole night

[results/hardware_every_5s.csv](../results/hardware_every_5s.csv) holds power, temperature, fan, graphics memory and RAM every five seconds for seven hours of tests. The card used 22 to 23.5GB of its 24GB. System RAM peaked at 23.5GB with all other programs on the PC.
