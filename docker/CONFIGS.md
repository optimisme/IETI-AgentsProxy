# CONFIGS

Models recomanats per programar segons VRAM.


## 128GB servidor multiusuari

Qwen4 35B A3B NVFP4 (TensorFold 1.4.3, 16 fluxos, 75k context, image input) — per defecte, en servei a la 2225 i la 2226
- `models/qwen4-35b-a3b-tensorfold-143-nvfp4-128gb.yml` (revisió `b5e5f103` del checkpoint, amb el capçal MTP actualitzat)
- `models/qwen4-35b-a3b-tensorfold-143-nvfp4-128gb-standalone.yml`: el mateix en un sol fitxer per a una màquina nova; ho baixa i compila tot (encara sense provar de zero)
- `models/qwen4-35b-a3b-tensorfold-142-nvfp4-128gb.yml`: el mateix amb TensorFold 1.4.2, com a tornada enrere

Qwen3.8 Flash Next MLX4bit (TensorFold, MTP=6, image input)
- `qwen38-flash-next-tensorfold-vontra-mlx-4bit-mtp-int8-ssd-vision-128gb`

Qwen3.6 35B A3B NVFP4 (vLLM, MTP=3, 75k context, image input)
- `models/qwen36-35b-a3b-vllm-nvidia-nvfp4-mtp-96gb.yml`

## 128GB monolloc

Qwen3.8 Flash Next MLX4bit (TensorFold, MTP=6, image input)
- `qwen38-flash-next-tensorfold-vontra-mlx-4bit-mtp-int8-ssd-vision-128gb`

Qwen3.8 27B UD-Q2_K_XL (llama.cpp, native MTP, 64k context)
- `models/qwen38-27b-llamacpp-unsloth-q2_k_xl-16gb.yml`

## 8GB monolloc

Qwen3.5 2B Q4_K_XL (llama.cpp, 130k context)
- `models/qwen35-2b-llamacpp-unsloth-ud-q4_k_xl-local.yml`
