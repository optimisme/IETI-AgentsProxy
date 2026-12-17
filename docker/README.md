# Models Docker

## Perfil vàlid per defecte: Qwen4-35B-A3B amb TensorFold 1.4.3 (16 de desembre)

El perfil [`qwen4-35b-a3b-tensorfold-143-nvfp4-128gb.yml`](models/qwen4-35b-a3b-tensorfold-143-nvfp4-128gb.yml)
és el que serveixen la 2225 i la 2226 des del 16 de desembre: TensorFold 1.4.3
sense cap patch nostre, compilat amb `-Dflashnext-qwen4-moe=true`, amb el mateix
checkpoint, revisió (`b5e5f103`) i paràmetres que el perfil de la 1.4.2.

Guanya en prompts llargs nous: 19,4 s un prompt fred de 74k (21,0 s amb la
1.4.2 el mateix dia). La resta queda igual dins del soroll: 432 tokens/s amb
setze fluxos, 239 en la càrrega d'agent de setze usuaris, i 75/80 codi, 18/20
eines i 16/16 format. Capacitat 16×74k: 356 s en fred, tornades de 159 i 181 s i
un mínim de 29 GiB lliures. S'arrenca amb
`TENSORFOLD_BIND_ADDRESS=0.0.0.0 TENSORFOLD_BIND_PORT=8000 TENSORFOLD_RESTART=unless-stopped`
i [`up-143-production.sh`](benchmarks/qwen4-35b-a3b-tf144-20261216/up-143-production.sh).
Per tornar a la 1.4.2 en un servidor:
`docker stop qwen4_35b_a3b_tensorfold_143_cuda` i
`docker start qwen4_35b_a3b_tensorfold_142_cuda`.

Aquest perfil necessita volums ja preparats. Per a una DGX Spark nova sense
aquest projecte hi ha
[`qwen4-35b-a3b-tensorfold-143-nvfp4-128gb-standalone.yml`](models/qwen4-35b-a3b-tensorfold-143-nvfp4-128gb-standalone.yml):
un sol fitxer que compila TensorFold 1.4.3, baixa els pesos (uns 44 GiB) i
arrenca el servidor. Encara no s'ha provat una instal·lació de zero.

La 1.4.4 es va provar el mateix dia i es va descartar: reté uns 11 GiB més amb
converses de mida variable i deixa 21 GiB lliures en la prova de capacitat. Hi
ha un avís obert d'esgotament de memòria en una GB10
([ashhart/TensorFold#8984](https://github.com/ashhart/TensorFold/issues/8984)),
que nosaltres no hem reproduït. Dades a
[`benchmarks/qwen4-35b-a3b-tf144-20261216/`](benchmarks/qwen4-35b-a3b-tf144-20261216/).

## Perfil anterior: Qwen4-35B-A3B amb TensorFold 1.4.2 (10 de desembre, revisió del 13)

El perfil [`qwen4-35b-a3b-tensorfold-142-nvfp4-128gb.yml`](models/qwen4-35b-a3b-tensorfold-142-nvfp4-128gb.yml)
és el que van servir la 2225 i la 2226 del 10 al 16 de desembre: TensorFold 1.4.2
sense cap patch nostre, compilat amb `-Dflashnext-qwen4-moe=true`, sobre el
checkpoint NVFP4 `RadixArk/Qwen4-35B-A3B-NVFP4`. Setze fluxos a 75k tokens, KV
bf16, drafts, raonament `low` i entrada d'imatges.

Des del 13 de desembre el perfil fixa la revisió `b5e5f103` del checkpoint, que
és la versió preferida: porta el capçal de drafts MTP que Qwen va actualitzar
el 7 de desembre. El model és el mateix i la qualitat mesurada també (76/80
codi, 18/20 eines, 16/16 format), però s'accepten més drafts per ronda (4,8
davant de 2,7 amb un flux) i el decode puja: 107 tokens/s amb un flux (abans
76), 236 amb quatre (179), 436 amb setze (358), i 233 en la càrrega d'agent de
setze usuaris (215). Cada flux de 75k ocupa 2,08 GiB en lloc d'1,93. La prova
de capacitat 16×74k no s'ha repetit amb aquesta revisió. Per tornar a la
revisió inicial: `TENSORFOLD_MODEL_REVISION=7d83fac3c8f038eebf69d6373e332853fb5001a7`.
Dades a [`benchmarks/qwen4-nvfp4-b5e5-20261213/results/`](benchmarks/qwen4-nvfp4-b5e5-20261213/results/).

Les xifres següents són de la revisió inicial (`7d83fac3`). Respecte de la 1.4.1 dona les
mateixes velocitats (359 tokens/s de decode amb setze fluxos, 213 en la càrrega
d'agent, 21 s un prompt fred de 74k) i tornades amb les setze finestres plenes
un 12% més ràpides (165 i 152 s davant de 188 i 172). Sense valors d'entorn
publica al port local 8007 sense reinici, per a proves; en servei s'arrenca amb
`TENSORFOLD_BIND_ADDRESS=0.0.0.0 TENSORFOLD_BIND_PORT=8000 TENSORFOLD_RESTART=unless-stopped`
i [`up.sh`](benchmarks/qwen4-35b-a3b-tf142-20261210/results/up.sh). El paquet TFQ5
publicat es va provar i descartar: va molt més lent (48 tokens/s amb setze
fluxos). Dades a
[`benchmarks/qwen4-35b-a3b-tf142-20261210/results/`](benchmarks/qwen4-35b-a3b-tf142-20261210/results/).

## Perfils retirats

El 17 de desembre es van treure els perfils que ja no s'utilitzen: Flash-Next de
128 GB (TensorFold Zig, TensorFold Python i vLLM), Inkling 2 Mini, Qwen3.8-27B
amb TensorFold i vLLM, Qwen3.6-35B-A3B de 96 GB i els Qwen4 amb TensorFold 1.4.1
i TFQ5. També es van treure les carpetes de proves de TensorFold Python, vLLM amb
Flash-Next, TensorFold 1.1.2, EXL3, snapshots i Qwen3.8-27B. La resta d'informes
continua a `benchmarks/` i a `archive/benchmarks/`; si citen un YAML o una carpeta
que ja no hi és, cal buscar-los a l'historial de git:

```bash
git log --diff-filter=D --name-only --oneline -- docker/models docker/archive/models docker/benchmarks
git show COMMIT^:docker/models/NOM_DEL_PERFIL.yml
```

## Execucio local en un Mac amb Apple Silicon

El perfil `models/qwen35-2b-llamacpp-unsloth-ud-q4_k_xl-local.yml` utilitza
llama.cpp b10853 amb CPU ARM64 dins de Docker Desktop. Prepara `tokens.env`
segons la seccio de tokens i arrenca Docker Desktop abans d'executar, des de `docker/`:

```bash
docker --context desktop-linux compose -f models/qwen35-2b-llamacpp-unsloth-ud-q4_k_xl-local.yml up -d
docker --context desktop-linux compose -f models/qwen35-2b-llamacpp-unsloth-ud-q4_k_xl-local.yml logs -f --tail 80
curl -fsS http://127.0.0.1:8000/health
curl -fsS http://127.0.0.1:8000/v1/models
```

Publica nomes a `127.0.0.1:8000`; la URL base OpenAI es
`http://127.0.0.1:8000/v1`. Els pesos i el projector BF16 es descarreguen
automaticament en un volum exclusiu. No necessita CUDA. Per aturar-lo conservant
els pesos, utilitza el mateix `docker --context desktop-linux compose -f ... down`.
En altres hosts, utilitza el context local de Docker corresponent.

## Aturar el model actual i arrencar-ne un altre

Executa les comandes dins de `docker/` al servidor GPU (o `~/docker` si nomes
hi has copiat aquesta carpeta). Consulta el nom del YAML del model en execucio:

```bash
docker ps --filter label=com.ieti.inference=true --format 'table {{.Names}}\t{{.Label "com.ieti.profile"}}\t{{.Status}}'
ls models/*.yml
```

Atura el perfil actual amb el seu YAML; conserva els pesos descarregats:

```bash
docker compose -f models/qwen38-27b-llamacpp-unsloth-q2_k_xl-16gb.yml down
```

Arrenca el nou perfil indicant el seu YAML:

```bash
docker compose -f models/qwen35-9b-llamacpp-unsloth-q6_k-12gb.yml up -d
docker compose -f models/qwen35-9b-llamacpp-unsloth-q6_k-12gb.yml logs -f --tail 80
```

Substitueix els noms dels exemples pels perfils que vols aturar i arrencar.
Tots publiquen el port 8000: primer atura l'anterior. La primera arrencada pot
trigar mentre descarrega pesos i prepara el runtime. Comprova l'estat i el model:

```bash
docker compose -f models/qwen35-9b-llamacpp-unsloth-q6_k-12gb.yml ps
curl -fsS http://127.0.0.1:8000/v1/models
```

Els contenidors anteriors a aquesta reorganitzacio no tenen l'etiqueta del YAML.
Si la primera comanda no els mostra, consulta la seccio de migracio abans d'arrencar.
Per una instal·lacio nova, prepara primer `tokens.env` com s'explica mes avall.

## Eliminar un model i els seus volums per recuperar espai

Indica el YAML exacte del perfil que vols eliminar. Consulta primer els seus
volums i imatges; els noms retornats per `config --volumes` coincideixen amb els
noms persistents dels volums en aquests YAML:

```bash
profile=models/qwen35-9b-llamacpp-unsloth-q6_k-12gb.yml
docker compose -f "$profile" config --volumes
docker compose -f "$profile" config --images
docker compose -f "$profile" down --volumes --rmi all
docker system df
```

Aixo elimina els contenidors (inclosos els logs i els fitxers del seu sistema de
fitxers), la xarxa del projecte i tots els volums del perfil: pesos, tokenizers,
GGUF i caches de runtime o pip. Tambe intenta eliminar les imatges del servei.
Les imatges o capes compartides amb altres contenidors poden continuar ocupant
espai; Docker pot rebutjar-ne l'eliminacio si encara estan en us. Els altres
perfils que comparteixen una imatge eliminada l'hauran de tornar a descarregar.
Una imatge `local/...` necessita tornar-se a importar o construir; conserva'n
una copia o la recepta abans d'eliminar-la si la voldras reutilitzar.

Si un volum antic encara existeix despres del `down`, comprova els contenidors
que el munten i elimina nomes aquell volum quan ja no estigui en us:

```bash
docker ps -a --filter volume=NOM_EXACTE_DEL_VOLUM
docker volume inspect NOM_EXACTE_DEL_VOLUM
docker volume rm NOM_EXACTE_DEL_VOLUM
```

Conserva el YAML si vols poder tornar a desplegar el perfil. Per retirar-lo tambe
del repositori, elimina'l **despres** de completar la neteja:

```bash
rm -- "$profile"
```

Actualitza `CONFIGS.md` i sincronitza la retirada als servidors. El fitxer de
tokens es compartit i es conserva. `down` sense `--volumes` conserva les caches.
No cal fer una neteja global de Docker per retirar un perfil.

Referencia: [volums Compose](https://docs.docker.com/reference/compose-file/volumes/)
i [opcions de down](https://docs.docker.com/reference/cli/docker/compose/down/).

## Estructura i requisits

- `models/*.yml`: un fitxer autonom per perfil, amb motor, arguments, identitat
  real, health check i volums. Cada YAML declara un `name` de projecte unic.
- `CONFIGS.md`: seleccio de models recomanats segons VRAM i tipus d'us.
- `SERVERS.md`: origen local, sincronitzacio i execucio remota.
- `tokens.env.example`: format del fitxer privat `tokens.env`.

Cal Docker amb Compose i un host GPU compatible amb el runtime del perfil.
No cal cap gestor, cataleg JSON ni carpeta de scripts. Els perfils experimentals
que necessiten preparar dependències o aplicar patches ho fan dins del YAML.
Els perfils que utilitzen una imatge `local/...` necessiten que aquesta imatge
ja existeixi al servidor; consulta el camp `image` del YAML.

No canviis el `name` del projecte ni els noms persistents dels volums quan ajustis
context o concurrencia. Els volums son exclusius de cada perfil, encara que
alguns perfils descarreguin els mateixos pesos. Cada YAML es fa servir tot sol,
sense combinar-lo amb altres fitxers `-f` ni sobreescriure el projecte amb `-p`.

## Preparar el token de Hugging Face

Crea el fitxer una sola vegada, sense sobreescriure un token existent:

```bash
[ -f tokens.env ] || cp tokens.env.example tokens.env
chmod 600 tokens.env
```

Edita `tokens.env` i posa el token a `HUGGINGFACE_ACCESS_TOKENS`. Si el perfil no
el necessita, deixa el valor buit. El fitxer esta ignorat per Git. Els YAML el
munten en mode lectura des de `../tokens.env` i exporten `HF_TOKEN` i
`HUGGING_FACE_HUB_TOKEN` dins del contenidor. Si falta el fitxer, l'arrencada falla
sense crear un directori amb el seu nom. Ja no hi ha cap pregunta interactiva ni
copia automatica del token des de l'entorn del host.

## Identitat del model i configuracio del proxy

Cada servidor publica la identitat dels pesos seleccionats, amb el repositori
i la quantitzacio quan correspon. Per exemple, el perfil Qwen4-35B-A3B NVFP4
publica `RadixArk/Qwen4-35B-A3B-NVFP4`. En GGUF amb un fitxer concret, publica el
nom d'aquell fitxer. Consulta sempre `/v1/models` despres d'arrencar.

Al web del proxy, executa **Autoconfigure** al proveidor corresponent i revisa
els valors detectats. **Apply and save** desa la mateixa identitat a **Upstream
model** i **OpenCode model alias**, juntament amb les capacitats detectades.
Actualitza la configuracio dels clients despres de canviar de model. Els
mappings d'una base de dades existent no canvien fins que apliques la descoberta.
Els proveidors que publiquen la mateixa identitat queden agrupats al proxy.

## Migracio dels desplegaments anteriors

La reorganitzacio inicial conservava els noms dels contenidors i volums de
perfil per reutilitzar les caches. Els projectes Compose tenen noms explicits diferents dels antics.

Abans del primer `up` al servidor, identifica el contenidor antic que publica
el port 8000 i el seu projecte:

```bash
docker ps -a --format 'table {{.Names}}\t{{.Ports}}\t{{.Label "com.docker.compose.project"}}'
docker inspect --format '{{index .Config.Labels "com.docker.compose.project.config_files"}}' NOM_DEL_CONTENIDOR
```

Atura i elimina nomes aquell contenidor, conservant els volums:

```bash
docker stop NOM_DEL_CONTENIDOR
docker rm NOM_DEL_CONTENIDOR
```

Si ja estava aturat, fes nomes `docker rm`. Revisa tambe els contenidors aturats
d'altres perfils abans d'arrencar-los amb els nous projectes. Pots eliminar una
xarxa antiga amb `docker network rm NOM_EXACTE_DE_LA_XARXA` quan no tingui cap
contenidor connectat. Despres fes `up -d` amb el nou YAML.

Compose pot avisar que un volum existent no pertany al nou projecte. Conserva'n
el nom i les dades; no acceptis recrear-lo si aixo n'elimina el contingut. Si la
versio de Compose en rebutja la reutilitzacio, conserva'l temporalment com a
`external: true` al YAML afectat fins a planificar la migracio. En aquest cas,
`down --volumes` no el retirara: cal la neteja explicita del volum indicada a dalt.

Les caches de perfils retirats no apareixen als YAML actuals. Revisa-les amb
`docker volume ls`, comprova qui les munta i elimina-les individualment quan
ja no calguin. Aixo inclou les antigues caches globals i de perfils retirats;
canviar els fitxers locals no elimina dades dels servidors.

## Afegir o validar un perfil

Copia el YAML mes semblant dins de `models/`, assigna un `name` de projecte,
un nom de contenidor i noms de volums exclusius, actualitza l'etiqueta
`com.ieti.profile` amb el nom del fitxer i configura la identitat real servida.
Mantén tota la logica d'arrencada dins del YAML. Actualitza `CONFIGS.md` si el
perfil forma part de la seleccio recomanada.
Valida sense arrencar contenidors:

```bash
for profile in models/*.yml; do
  docker compose -f "$profile" config --quiet || break
done
```

La validacio del YAML no comprova compatibilitat GPU, qualitat, multimodalitat
ni rendiment; registra aquests resultats als comentaris del YAML quan es provin.
