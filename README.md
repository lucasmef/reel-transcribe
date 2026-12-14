# Reel Transcribe

CLI local para baixar um Reel publico do Instagram e transcrever toda a fala
no proprio Mac, com Whisper (`whisper-large-v3-turbo` via MLX). O audio nao sai
do computador e nenhuma chave de API e necessaria. Quando a fala estiver em
outro idioma, a transcricao sai no idioma original e a CLI informa o idioma
detectado. Links de posts publicos com fotos (inclusive carrosseis) tambem sao
aceitos: as fotos sao salvas em ordem, na maior resolucao disponivel, junto da
legenda original em TXT UTF-8.

Ao concluir, ela salva na pasta configurada como destino padrao dois arquivos
com o mesmo nome. O destino padrao e `~/Videos/reel-transcribe`.
Use `--output` ou a variavel `REEL_TRANSCRIBE_OUTPUT` para personaliza-lo:

```text
2026-06-06-Primeira frase do Reel.mp4
2026-06-06-Primeira frase do Reel.txt
```

Se a fala nao estiver em portugues, o nome fica neutro, com o idioma detectado:
`2026-06-06-reel-en.mp4` e `2026-06-06-reel-en.txt`.

Para posts com imagem, os arquivos sao salvos em:

```text
~/Downloads/CODIGO-1.jpg
~/Downloads/CODIGO-2.jpg
~/Downloads/CODIGO-legenda.txt
```

## O que você pode fazer

- Salvar um Reel e sua transcrição integral, feita localmente.
- Transcrever vídeos em outros idiomas no idioma original, com o idioma detectado.
- Baixar fotos de posts e carrosséis com a legenda original.
- Escolher as pastas de saída e usar a sessão de um navegador explicitamente.

## Requisitos

- macOS com Apple Silicon (M1 ou mais recente) para transcrever videos. Em
  Windows e Linux, apenas o download de fotos e legendas funciona.
- Python 3.11 ou mais recente
- `ffmpeg`: o do `PATH` e usado se existir; caso contrario, a CLI usa o binario
  instalado pelo pacote `imageio-ffmpeg`, sem configuracao extra.
- Cerca de 1,6 GB livres para o modelo Whisper. Na primeira transcricao ele e
  baixado do Hugging Face para `~/.cache/huggingface`; depois tudo roda offline.

## Instalacao

Clone o repositório e entre na pasta:

```sh
git clone https://github.com/lucasmef/reel-transcribe.git
cd reel-transcribe
```

### macOS e Linux

Com Python e `ffmpeg` disponíveis no `PATH`:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e .
reel-transcribe "https://www.instagram.com/reel/CODIGO/"
```

### Windows

Abra o PowerShell na pasta do projeto:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e .
```

No Windows, a CLI baixa fotos e legendas; a transcricao exige Mac com Apple Silicon.

## Uso

```powershell
reel-transcribe "https://www.instagram.com/reel/CODIGO/"
```

Para baixar as fotos de um post/carrossel e sua legenda:

```powershell
reel-transcribe "https://www.instagram.com/p/CODIGO/"
```

Escolha outro diretorio, outro modelo Whisper (repositorio MLX do Hugging Face
ou pasta local com `config.json` e `weights.safetensors`) ou force o idioma:

```sh
reel-transcribe "URL" --output ~/Videos --model ~/modelos/whisper-large-v3-turbo
reel-transcribe "URL" --language pt
```

A variavel `REEL_TRANSCRIBE_MODEL` define o modelo padrao.

Escolha outro diretorio para imagens:

```powershell
reel-transcribe "URL" --image-output "~/Downloads"
```

Consulte todas as opcoes:

```powershell
reel-transcribe --help
```

## Comportamento e erros

- Por padrao, nenhum cookie do navegador e lido. Se o Instagram exigir uma
  sessao, use explicitamente `--cookies-from-browser safari` (ou outro navegador
  listado em `--help`). Isso usa sua conta; baixe apenas conteudo autorizado.
- Fotos e legendas sao publicadas na pasta Downloads do usuario por padrao.
- Posts com imagem usam o codigo do post e o indice da imagem, sem data:
  `CODIGO-1.jpg`, `CODIGO-2.jpg`, etc.
- A legenda e salva como `CODIGO-legenda.txt`, preservando quebras de linha,
  emojis, hashtags e mencoes. Posts sem legenda geram um TXT vazio. Se a legenda
  estiver indisponivel, as fotos ainda sao salvas e um aviso e exibido.
- Em carrosseis mistos, apenas as fotos sao baixadas; capas de videos sao ignoradas.
- Repetir o mesmo post reutiliza os mesmos nomes e substitui os arquivos,
  evitando duplicados.
- O modelo padrao e `mlx-community/whisper-large-v3-turbo`. Um Reel de 30 s
  leva poucos segundos para transcrever num Mac M-series.
- Para videos, o nome comeca pela data local da execucao e nao inclui o codigo
  do Reel.
- O audio e extraido como WAV mono de 16 kHz e transcrito localmente; nada e
  enviado a servicos externos.
- O TXT contem texto corrido, sem timestamps, com paragrafos nas pausas longas.
- A fala sai no idioma original. A CLI imprime `Idioma: <codigo>` ao final.
- Caracteres invalidos e nomes reservados do Windows sao removidos.
- Se a transcricao falhar depois do download, o video e preservado como
  `AAAA-MM-DD-reel.mp4` e nenhum TXT parcial e criado.
- Arquivos temporarios sao removidos ao final.
- Imagens sao baixadas apenas por HTTPS de `cdninstagram.com` ou `fbcdn.net`,
  incluindo seus subdominios. Redirecionamentos sao validados da mesma forma.
- Cada imagem tem limite de 20 MiB e os metadados, de 5 MiB. O download de video
  usa o limite de tamanho do yt-dlp (512 MiB quando o tamanho e conhecido), e a
  extracao de audio tem limite de 10 minutos. O ffmpeg nao recebe acesso a
  protocolos de rede durante a extracao.
- A ferramenta nao contorna controles de acesso. Baixe somente conteudo que
  voce tenha direito de usar.

## Desenvolvimento

```powershell
python -m pip install -e ".[dev]"
pytest
```

Os testes usam simulacoes do downloader e do Whisper; a suite normal nao acessa
a rede nem carrega o modelo.

Consulte [SECURITY.md](SECURITY.md) para orientacoes sobre credenciais, envio de
audio e relatos privados de vulnerabilidades.

## Privacidade e arquivos locais

A transcrição roda inteiramente no computador: vídeo e áudio não são enviados
a nenhum serviço. Cookies de navegador só são acessados quando você informa
`--cookies-from-browser`.

O `.gitignore` exclui credenciais `.env`, cookies, logs, a pasta `output/`,
ambientes virtuais e arquivos de build. Guarde downloads pessoais fora do
código versionado. Nunca inclua chaves reais em exemplos ou commits.

## Estrutura do projeto

- `src/reel_transcribe/`: CLI, downloads, extração de áudio e transcrição.
- `tests/`: testes automatizados com dados simulados.
- `.github/workflows/`: testes e verificações de segurança no GitHub.
- `SECURITY.md`: tratamento de credenciais e relatos de vulnerabilidades.
