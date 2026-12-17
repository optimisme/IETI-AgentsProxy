# Arxiu de proves TensorFold Zig

Patches i campanyes de TensorFold Zig amb Flash-Next, superats per
[la build 1.1.7](../benchmarks/tensorfold-zig-117-20261027/REPORT.md) i, des del
desembre, per Qwen4-35B-A3B. Els perfils YAML d'aquestes proves es van retirar el
17 de desembre i només són a l'historial de git.

Es conserven com a registre: 1.1.0 (`tensorfold-110-*`), 1.1.2, 1.1.4, les proves
Zig INT4 i NVIDIA FP4 del 18 d'octubre i els patches corresponents. L'estructura
replica `docker/` (`benchmarks/`, `patches/`), de manera que els camins
relatius entre elements arxivats continuen funcionant; els scripts que apunten a
`~/docker/models/...` a la màquina de proves s'han de corregir abans de tornar-los
a executar.

Es queden fora de l'arxiu perquè els scripts actuals en depenen:
`tensorfold-zig-114-parity-20261024` (agent i comprovacions),
`tensorfold-zig-114-ssd-batch-20261024` (mòdul de l'agent),
`tensorfold-zig-cache-tuning-20261018` (fixtures de capacitat),
`tensorfold-zig-release112-20261023` (sonda JPEG de la campanya vLLM) i
`tensorfold-zig-116-mixed-20261026` (build 1.1.6 de recanvi).
